import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm
from tqdm import tqdm  
import seaborn as sns
import pandas as pd
from viga import*

# =========================
# PARÁMETROS DEL MODELO
# =========================
# VIGA PRINCIPAL 
etiqueta = "Portico 6"
b = 0.40  # Ancho de la viga (m)
h = 0.70  # Altura de la viga (m)
a = 0.65  # Dimensión de la columna (m)
B = 5.50  # Ancho del edificio (m)
L = 7.50  # Longitud del edificio (m)
H = 3.50  # Altura del edificio (m)
rho = 2400  # Densidad del concreto (kg/m³)
DeadLosa = 300  # Carga muerta de la losa (kg/m²)
Live = 250  # Carga viva de la losa (kg/m²)
Acabados = 100  # Carga de acabados (kg/m²)


# =========================
# PARÁMETROS MONTE CARLO
# =========================
N_ITER = 100000

# =========================
# DISTRIBUCIONES
# =========================
def sample_b(n):
    return np.random.triangular(b-0.02, b , b+0.02, size=n)

def sample_h(n):
    return np.random.triangular(h-0.05, h, h+0.05, size=n)

def sample_a(n):
    return np.random.triangular(a-0.02, a, a+0.02, size=n)

def sample_rho(n):
    mu, sigma = 2400, 0.05*2400
    return np.random.normal(mu, sigma, size=n)

def sample_DeadLosa(n):
    mu, sigma = 300, 0.10*300
    return np.random.normal(mu, sigma, size=n)

def sample_Live(n):
    mu, sigma = 250, 0.40*250
    return np.random.normal(mu, sigma, size=n)

def sample_Acabados(n):
    mu, sigma = 100, 0.20*100
    return np.random.normal(mu, sigma, size=n)

def sample_Tabiqueria(n):
    mu, sigma = 150, 0.20*150
    return np.random.normal(mu, sigma, size=n)

# =========================
# SIMULACIÓN MONTE CARLO
# =========================
momentos_pos = []
momentos_neg = []
b_samples = sample_b(N_ITER)
h_samples = sample_h(N_ITER)
a_samples = sample_a(N_ITER)
rho_samples = sample_rho(N_ITER)
DeadLosa_samples = sample_DeadLosa(N_ITER)
Live_samples = sample_Live(N_ITER)
Acabados_samples = sample_Acabados(N_ITER)
Tabiqueria_samples = sample_Tabiqueria(N_ITER)


for i in tqdm(range(N_ITER), desc="Simulando Monte Carlo"):
    b = b_samples[i]
    h = h_samples[i]
    a = a_samples[i]
    rho = rho_samples[i]
    DeadLosa = DeadLosa_samples[i]
    Live = Live_samples[i]
    Acabados = Acabados_samples[i]
    Tabiqueria = Tabiqueria_samples[i]

    
    M_pos, M_neg = calcular_momentos(
        rho, a, b, h, B, L, H,
        DeadLosa, Live, Acabados, Tabiqueria
    )
    momentos_pos.append(M_pos)
    momentos_neg.append(M_neg)

momentos_pos = np.array(momentos_pos)
momentos_neg = np.array(momentos_neg)

# =========================
# GRÁFICOS DE RESULTADOS
# =========================
def plot_histogram(data, title, color):
    plt.figure(figsize=(10, 6))
    sns.set(style="whitegrid")
    sns.histplot(data, bins=50, kde=True, color=color, edgecolor='black', alpha=0.75)
    mu = np.mean(data)
    plt.axvline(mu, color='blue', linestyle='--', linewidth=2, label=f'Media = {mu:.2f}')
    plt.title(title, fontsize=16, fontweight='bold')
    plt.xlabel('Momento (kgm)', fontsize=13)
    plt.ylabel('Frecuencia', fontsize=13)
    plt.legend(fontsize=12)
    plt.tight_layout()
    plt.savefig('Imágenes/'+ etiqueta + "/"+ title + '-' + etiqueta, dpi=300)
    plt.show()

def plot_cumulative(data, title, color):
    sorted_data = np.sort(data)
    cum_prob = np.linspace(0, 1, len(sorted_data))
    mu = np.mean(data)
    p95 = np.percentile(data, 95)
    plt.figure(figsize=(10, 6))
    sns.set(style="whitegrid")
    plt.plot(sorted_data, cum_prob, color=color, linewidth=2)
    plt.axvline(mu, color='blue', linestyle='--', linewidth=2, label=f'Media = {mu:.2f}')
    plt.axvline(p95, color='red', linestyle='--', linewidth=2, label=f'P95 = {p95:.2f}')
    plt.title(title, fontsize=16, fontweight='bold')
    plt.xlabel('Momento (kgm)', fontsize=13)
    plt.ylabel('Probabilidad acumulada', fontsize=13)
    plt.legend(fontsize=12)
    plt.tight_layout()
    plt.savefig('Imágenes/'+ etiqueta + "/"+ title + '-' + etiqueta , dpi=300)
    plt.show()


def plot_cumulative1(data, title, color):
    sorted_data = np.sort(data)
    cum_prob = np.linspace(0, 1, len(sorted_data))
    mu = np.mean(data)
    p5 = np.percentile(data, 5)
    plt.figure(figsize=(10, 6))
    sns.set(style="whitegrid")
    plt.plot(sorted_data, cum_prob, color=color, linewidth=2)
    plt.axvline(mu, color='blue', linestyle='--', linewidth=2, label=f'Media = {mu:.2f}')
    plt.axvline(p5, color='red', linestyle='--', linewidth=2, label=f'P5 = {p5:.2f}')
    plt.title(title, fontsize=16, fontweight='bold')
    plt.xlabel('Momento (kgm)', fontsize=13)
    plt.ylabel('Probabilidad acumulada', fontsize=13)
    plt.legend(fontsize=12)
    plt.tight_layout()
    plt.savefig('Imágenes/'+ etiqueta + "/"+ title + '-' + etiqueta , dpi=300)
    plt.show()

plot_histogram(momentos_pos, "Distribución de Momento Máximo Positivo", "seagreen")
plot_histogram(momentos_neg, "Distribución de Momento Máximo Negativo", "darkorange")
plot_cumulative(momentos_pos, "Función Acumulada - Momento Positivo", "seagreen")
plot_cumulative1(momentos_neg, "Función Acumulada - Momento Negativo", "darkorange")

df_momentos_pos = pd.DataFrame(momentos_pos, columns=["Momento Positivo"])
df_momentos_pos["Iteración"] = np.arange(1, N_ITER + 1) 
df_momentos_pos = df_momentos_pos[["Iteración", "Momento Positivo"]] 
df_momentos_neg = pd.DataFrame(momentos_neg, columns=["Momento Negativo"])
df_momentos_neg["Iteración"] = np.arange(1, N_ITER + 1)  
df_momentos_neg = df_momentos_neg[["Iteración", "Momento Negativo"]]  
df_momentos_pos.to_excel(f'Imágenes/{etiqueta}/momentos_pos_{etiqueta}.xlsx', index=False)
df_momentos_neg.to_excel(f'Imágenes/{etiqueta}/momentos_neg_{etiqueta}.xlsx', index=False)

# =========================
# DIAGRAMA DE TORNADO
# =========================

def tornado_plot(calcular_momentos, variables_base, etiquetas, etiqueta, tipo='positivo'):
    influencias = []
    muestras = {k: f(N_ITER) for k, f in variables_base.items()}
    valores_p50 = {k: np.percentile(muestras[k], 50) for k in variables_base.keys()}
    M_base_pos, M_base_neg = calcular_momentos(
        valores_p50['rho'], valores_p50['a'], valores_p50['b'], valores_p50['h'], B, L, H,
        valores_p50['DeadLosa'], valores_p50['Live'], valores_p50['Acabados'], valores_p50['Tabiqueria']
    )
    M_base = M_base_pos if tipo == 'positivo' else M_base_neg

    for nombre in variables_base.keys():
        p10 = np.percentile(muestras[nombre], 10)
        p90 = np.percentile(muestras[nombre], 90)

        v_p10 = valores_p50.copy(); v_p10[nombre] = p10
        M10_pos, M10_neg = calcular_momentos(
            v_p10['rho'], v_p10['a'], v_p10['b'], v_p10['h'], B, L, H,
            v_p10['DeadLosa'], v_p10['Live'], v_p10['Acabados'], v_p10['Tabiqueria']
        )
        M10 = M10_pos if tipo == 'positivo' else M10_neg

        v_p90 = valores_p50.copy(); v_p90[nombre] = p90
        M90_pos, M90_neg = calcular_momentos(
            v_p90['rho'], v_p90['a'], v_p90['b'], v_p90['h'], B, L, H,
            v_p90['DeadLosa'], v_p90['Live'], v_p90['Acabados'], v_p90['Tabiqueria']
        )
        M90 = M90_pos if tipo == 'positivo' else M90_neg

        influencias.append({
            'variable': etiquetas[nombre],
            'p10': M10,
            'p50': M_base,
            'p90': M90,
            'amplitud': abs(M90 - M10)
        })

    influencias.sort(key=lambda x: x['amplitud'], reverse=True)
    labels = [v['variable'] for v in influencias]
    p10 = np.array([v['p10'] for v in influencias])
    p50 = np.array([v['p50'] for v in influencias])
    p90 = np.array([v['p90'] for v in influencias])
    left_span = p50 - p10
    right_span = p90 - p50
    y = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(12, 7))
    ax.barh(y, -left_span, left=p50, color='royalblue', edgecolor='black', height=0.6, label='High input')
    ax.barh(y, right_span, left=p50, color='firebrick', edgecolor='black', height=0.6, label='Low input')
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=12)
    ax.invert_yaxis()
    ax.set_xlabel("Bending Moment (kgm)", fontsize=13)
    ax.set_title(f"Tornado Diagram - {'Positive' if tipo == 'positivo' else 'Negative'} Moment", fontsize=15, fontweight="bold")
    margen = max(abs(p10 - p50).max(), abs(p90 - p50).max()) * 1.2
    centro = p50.mean()
    ax.set_xlim([centro - margen, centro + margen])
    ax.axvline(centro, color='black', linestyle='--')
    ax.grid(axis='x', linestyle='--', alpha=0.6)
    ax.legend()
    plt.tight_layout()
    plt.savefig(f'Imágenes/{etiqueta}/Tornado_P10_P90_{tipo}-{etiqueta}.png', dpi=300)
    plt.show()

variables_base = {
    'b': sample_b,
    'h': sample_h,
    'a': sample_a,
    'rho': sample_rho,
    'DeadLosa': sample_DeadLosa,
    'Live': sample_Live,
    'Acabados': sample_Acabados,
    'Tabiqueria': sample_Tabiqueria
}

etiquetas = {
    'b': "Beam width",
    'h': "Beam height",
    'a': "Column dimension",
    'rho': "Concrete density",
    'DeadLosa': "Dead load of the slab",
    'Live': "Live load",
    'Acabados': "Finishes load",
    'Tabiqueria': "Partition Wall load"
}

tornado_plot(calcular_momentos, variables_base, etiquetas, etiqueta, tipo='positivo')
tornado_plot(calcular_momentos, variables_base, etiquetas, etiqueta, tipo='negativo')
