import tkinter as tk
import random
import math
import argparse

# parametros pela linha de comando (valores padrao como default)
p = argparse.ArgumentParser()
p.add_argument("-n", type=int, default=15, help="numero de esferas")
p.add_argument("--largura", type=int, default=900, help="largura da janela")
p.add_argument("--altura", type=int, default=600, help="altura da janela")
p.add_argument("--vel", type=float, default=200, help="velocidade media (pixels/s)")
p.add_argument("--dt", type=float, default=0.002, help="intervalo de integracao (s)")
args = p.parse_args()

N = args.n  # n de esferas
W = args.largura
H = args.altura
dt = args.dt  # intervalo de integracao
vel = args.vel # velocidade media
raio = 15   # raio fixo
massa = 1   # todas as esferas tem a mesma massa

# listas com posicao e velocidade de cada esfera
x = []
y = []
vx = []
vy = []
cor = []

# inicializa as esferas com posicao e velocidade aleatorias
for i in range(N):
    for tentativa in range(10000):
        xi = random.uniform(raio, W - raio)   # pra nao nascer fora da tela
        yi = random.uniform(raio, H - raio)
        livre = True
        for j in range(i):   # nao deixa nascer em cima de outra esfera
            if math.hypot(xi - x[j], yi - y[j]) < 2 * raio:
                livre = False
        if livre:
            break
    else:
        print("nao coube todas as esferas na janela, diminua o N")
        exit()

    angulo = random.uniform(0, 2 * math.pi)
    modulo = random.uniform(0.5 * vel, 1.5 * vel)
    x.append(xi)
    y.append(yi)
    vx.append(modulo * math.cos(angulo))
    vy.append(modulo * math.sin(angulo))
    cor.append("#%02x%02x%02x" % (random.randint(60, 255),
                                  random.randint(60, 255),
                                  random.randint(60, 255)))

# abre a janela
janela = tk.Tk()
janela.title("Simulacao de colisoes")
canvas = tk.Canvas(janela, width=W, height=H, bg="#145a2d")
canvas.pack()

circulos = []
setas = []
for i in range(N):
    circulos.append(canvas.create_oval(0, 0, 1, 1, fill=cor[i], outline="black"))
    setas.append(canvas.create_line(0, 0, 0, 0, fill="white", width=2))
texto = canvas.create_text(10, 10, anchor="nw", fill="white", font=("Courier", 11))

mostrar_setas = True


def tecla_m(evento):
    global mostrar_setas
    mostrar_setas = not mostrar_setas


janela.bind("<m>", tecla_m)


def passo():
    # 1) atualiza as posicoes: x(novo) = x(atual) + vx * dt
    for i in range(N):
        x[i] += vx[i] * dt
        y[i] += vy[i] * dt

        # 2) colisao com as paredes
        if x[i] - raio < 0:   # borda esquerda da esfera
            vx[i] = abs(vx[i])
        elif x[i] + raio > W: # borda direita da esfera
            vx[i] = -abs(vx[i])
            
        if y[i] - raio < 0: # borda superior da esfera
            vy[i] = abs(vy[i])
        elif y[i] + raio > H: # borda inferior da esfera
            vy[i] = -abs(vy[i])

    # 3) colisao entre as esferas
    for i in range(N):
        for j in range(i + 1, N): # dois for pra testar um par de esfera por vez
            
            # verifica se as duas esferas estao se tocando
            dx = x[j] - x[i] 
            dy = y[j] - y[i]
            d = math.sqrt(dx * dx + dy * dy) # distancia dos dois centros em linha reta

            if d < 2 * raio and d != 0:   # esferas se tocando
                # vetor normal (de i para j) e vetor tangente
                nx = dx / d # deixa a seta com comprimento unitario (so a direcao)
                ny = dy / d
                tx = -ny # encontrar a tangente
                ty = nx

                # componentes da velocidade na normal e na tangente
                v1n = vx[i] * nx + vy[i] * ny
                v1t = vx[i] * tx + vy[i] * ty
                v2n = vx[j] * nx + vy[j] * ny
                v2t = vx[j] * tx + vy[j] * ty

                # massas iguais: troca as velocidades normais, tangentes nao mudam
                # (so troca se estiverem se aproximando)
                if v1n > v2n:
                    v1n, v2n = v2n, v1n
                    vx[i] = v1n * nx + v1t * tx
                    vy[i] = v1n * ny + v1t * ty
                    vx[j] = v2n * nx + v2t * tx
                    vy[j] = v2n * ny + v2t * ty

                # afasta as esferas pra nao ficarem sobrepostas
                sobra = 2 * raio - d
                x[i] -= nx * sobra / 2
                y[i] -= ny * sobra / 2
                x[j] += nx * sobra / 2
                y[j] += ny * sobra / 2


def desenhar():
    for i in range(N):
        canvas.coords(circulos[i], x[i] - raio, y[i] - raio, x[i] + raio, y[i] + raio)
        # seta do momento linear p = m*v (escala so pra ficar visivel)
        canvas.coords(setas[i], x[i], y[i],
                      x[i] + massa * vx[i] * 0.2, y[i] + massa * vy[i] * 0.2)
        if mostrar_setas:
            canvas.itemconfigure(setas[i], state="normal")
        else:
            canvas.itemconfigure(setas[i], state="hidden")

    # momento linear total e energia cinetica
    px = 0
    py = 0
    energia = 0
    for i in range(N):
        px += massa * vx[i]
        py += massa * vy[i]
        energia += 0.5 * massa * (vx[i] ** 2 + vy[i] ** 2)

    canvas.itemconfigure(texto, text=(
        "N = %d   dt = %s\n"
        "Momento linear total: px = %.1f  py = %.1f\n"
        "Energia cinetica total: %.1f\n"
        "tecla M: mostra/esconde os vetores de momento" % (N, dt, px, py, energia)))


# quantos passos de tamanho dt cabem em um frame (60 fps)
passos_por_frame = max(1, round(1 / 60 / dt))


def loop():
    for k in range(passos_por_frame):
        passo()
    desenhar()
    janela.after(16, loop)


loop()
janela.mainloop()
