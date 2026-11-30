#!/usr/bin/env python3
"""
Simulação de colisões entre esferas (bolas de sinuca) em 2D.

Instalação:   pip install pygame numpy
Execução:     python sinuca.py
Exemplos:     python sinuca.py -n 30 --vel 300 --dt 0.002
              python sinuca.py --largura 1200 --altura 700 --restituicao 0.95

Teclas:  M = mostrar/ocultar vetores de momento linear
         ESPAÇO = pausar     R = reiniciar     ESC = sair
"""
import argparse
import numpy as np
import pygame


# ----------------------------------------------------------------------------
# Parâmetros (linha de comando)
# ----------------------------------------------------------------------------
def ler_parametros():
    p = argparse.ArgumentParser(description="Simulação de colisões de esferas 2D")
    p.add_argument("-n", "--num", type=int, default=16, help="número de esferas")
    p.add_argument("--largura", type=int, default=1000, help="largura da janela (px)")
    p.add_argument("--altura", type=int, default=600, help="altura da janela (px)")
    p.add_argument("--vel", type=float, default=250.0, help="velocidade média inicial (px/s)")
    p.add_argument("--dt", type=float, default=0.002, help="intervalo de integração (s)")
    p.add_argument("--raio", type=float, default=18.0, help="raio base das esferas (px)")
    p.add_argument("--restituicao", type=float, default=1.0,
                   help="coef. de restituição (1 = elástica, <1 perde energia)")
    p.add_argument("--semente", type=int, default=None, help="semente aleatória")
    return p.parse_args()


# ----------------------------------------------------------------------------
# Inicialização
# ----------------------------------------------------------------------------
def inicializar(args, rng):
    N = args.num
    # massas aleatórias; raio proporcional a sqrt(massa) (massa ~ área)
    m = rng.uniform(0.5, 2.0, N)
    r = args.raio * np.sqrt(m)

    # posições aleatórias sem sobreposição inicial
    x = np.zeros(N)
    y = np.zeros(N)
    for i in range(N):
        for _ in range(10000):
            xi = rng.uniform(r[i], args.largura - r[i])
            yi = rng.uniform(r[i], args.altura - r[i])
            if all(np.hypot(xi - x[j], yi - y[j]) > r[i] + r[j] for j in range(i)):
                x[i], y[i] = xi, yi
                break
        else:
            raise RuntimeError("Não coube todas as esferas: reduza N ou o raio.")

    # velocidades aleatórias com módulo médio ~ args.vel
    ang = rng.uniform(0, 2 * np.pi, N)
    mod = rng.exponential(args.vel, N).clip(0.2 * args.vel, 3 * args.vel)
    vx = mod * np.cos(ang)
    vy = mod * np.sin(ang)

    cores = [tuple(int(c) for c in rng.integers(60, 255, 3)) for _ in range(N)]
    return x, y, vx, vy, m, r, cores


# ----------------------------------------------------------------------------
# Física
# ----------------------------------------------------------------------------
def passo(x, y, vx, vy, m, r, dt, W, H, e):
    N = len(x)

    # 1) atualiza posições: x(novo) = x(atual) + vx*dt
    x += vx * dt
    y += vy * dt

    # 2) colisões com as paredes (reflete a velocidade e corrige a posição)
    esq = x - r < 0
    x[esq] = r[esq]
    vx[esq] = -e * vx[esq]
    dir_ = x + r > W
    x[dir_] = W - r[dir_]
    vx[dir_] = -e * vx[dir_]

    topo = y - r < 0
    y[topo] = r[topo]
    vy[topo] = -e * vy[topo]
    base = y + r > H
    y[base] = H - r[base]
    vy[base] = -e * vy[base]

    # 3) colisões entre esferas
    dx = x[None, :] - x[:, None]
    dy = y[None, :] - y[:, None]
    dist2 = dx * dx + dy * dy
    soma_r = r[None, :] + r[:, None]
    i_idx, j_idx = np.where(np.triu(dist2 < soma_r ** 2, k=1))

    for i, j in zip(i_idx, j_idx):
        d = np.sqrt(dist2[i, j])
        if d == 0:
            continue
        nx, ny = dx[i, j] / d, dy[i, j] / d          # normal de i para j

        # recalcula com valores atuais (pares anteriores podem ter alterado)
        dxn, dyn = x[j] - x[i], y[j] - y[i]
        d = np.hypot(dxn, dyn)
        if d == 0:
            continue
        nx, ny = dxn / d, dyn / d

        # separa as esferas (correção de sobreposição, ponderada pela massa)
        sobra = r[i] + r[j] - d
        if sobra > 0:
            mt = m[i] + m[j]
            x[i] -= nx * sobra * m[j] / mt
            y[i] -= ny * sobra * m[j] / mt
            x[j] += nx * sobra * m[i] / mt
            y[j] += ny * sobra * m[i] / mt

        # velocidade relativa ao longo da normal
        vrel = (vx[i] - vx[j]) * nx + (vy[i] - vy[j]) * ny
        if vrel <= 0:        # já estão se afastando
            continue

        # impulso (conserva momento linear total; elástica se e = 1)
        J = (1 + e) * vrel / (1 / m[i] + 1 / m[j])
        vx[i] -= J / m[i] * nx
        vy[i] -= J / m[i] * ny
        vx[j] += J / m[j] * nx
        vy[j] += J / m[j] * ny


# ----------------------------------------------------------------------------
# Programa principal
# ----------------------------------------------------------------------------
def main():
    args = ler_parametros()
    rng = np.random.default_rng(args.semente)
    W, H = args.largura, args.altura

    pygame.init()
    tela = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Simulação de colisões - bolas de sinuca")
    fonte = pygame.font.SysFont("consolas,monospace", 15)
    fonte_num = pygame.font.SysFont("arial", 13, bold=True)
    relogio = pygame.time.Clock()

    x, y, vx, vy, m, r, cores = inicializar(args, rng)
    mostrar_p = True
    pausado = False
    FPS = 60
    passos_por_quadro = max(1, int(round(1.0 / FPS / args.dt)))   # tempo real

    rodando = True
    while rodando:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                rodando = False
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    rodando = False
                elif ev.key == pygame.K_SPACE:
                    pausado = not pausado
                elif ev.key == pygame.K_m:
                    mostrar_p = not mostrar_p
                elif ev.key == pygame.K_r:
                    x, y, vx, vy, m, r, cores = inicializar(args, rng)

        if not pausado:
            for _ in range(passos_por_quadro):
                passo(x, y, vx, vy, m, r, args.dt, W, H, args.restituicao)

        # ---- desenho ----
        tela.fill((20, 90, 45))                       # feltro verde
        pygame.draw.rect(tela, (90, 55, 25), (0, 0, W, H), 6)

        for i in range(len(x)):
            pos = (int(x[i]), int(y[i]))
            pygame.draw.circle(tela, cores[i], pos, int(r[i]))
            pygame.draw.circle(tela, (0, 0, 0), pos, int(r[i]), 1)
            txt = fonte_num.render(str(i + 1), True, (0, 0, 0))
            tela.blit(txt, txt.get_rect(center=pos))
            if mostrar_p:   # vetor momento p = m*v (escala visual)
                fim = (int(x[i] + m[i] * vx[i] * 0.12), int(y[i] + m[i] * vy[i] * 0.12))
                pygame.draw.line(tela, (255, 255, 255), pos, fim, 2)

        # ---- grandezas físicas ----
        px = np.sum(m * vx)
        py = np.sum(m * vy)
        ec = 0.5 * np.sum(m * (vx ** 2 + vy ** 2))
        linhas = [
            f"N = {len(x)}   dt = {args.dt}   e = {args.restituicao}",
            f"P total = ({px:9.1f}, {py:9.1f})",
            f"E cinetica = {ec:12.1f}",
            "M: momentos | ESPACO: pausa | R: reiniciar",
        ]
        for k, l in enumerate(linhas):
            tela.blit(fonte.render(l, True, (255, 255, 255)), (12, 10 + 18 * k))

        pygame.display.flip()
        relogio.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()