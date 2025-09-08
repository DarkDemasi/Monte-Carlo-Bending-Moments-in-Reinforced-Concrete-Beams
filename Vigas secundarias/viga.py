import openseespy.opensees as ops
import opsvis as opsv
import matplotlib.pyplot as plt
import numpy as np

def calcular_momentos(ρ,a,b,h,B,L,H,DeadLosa,Live,Acabados,Tabiquería):


    ops.wipe() # Limpiar el modelo
    ops.model('basic', '-ndm', 3, '-ndf', 6)  # Crear un modelo básico en 3D con 6 grados de libertad por nodo

    # Unidades bsae mks
    m = 1
    kg = 1 
    s = 1

    # Otra unidades
    cm = 0.01 * m
    kgf = 9.81 * kg * m / s**2
    tonf = 1000 * kgf

    # Constantes física
    g = 9.81 * m / s**2

    fc = 210*kg/cm**2
    E = 150*fc**0.5*kgf/cm**2 # Módulo de elasticidad
    G = 0.5*E/(1+0.2)         # Módulo de elasticidad cortante


    B = B*m
    L = L*m
    H = H*m

    # Viga
    b,h = b*m, h*m

    # Columna
    a = a * m

    # Densidad del concreto
    ρ = ρ*kg/m**3


    # nodos
    ops.node(1, 0, 0, 0)
    ops.node(2, L, 0, 0)
    ops.node(3, L, B, 0)
    ops.node(4, 0, B, 0)

    ops.node(5, 0, 0, H)
    ops.node(6, L, 0, H)    
    ops.node(7, L, B, H)
    ops.node(8, 0, B, H)

    # Propiedades de  los elementos
    A_col = a**2
    Iz_col = a**4 / 12
    Iy_col = Iz_col

    A_beam = b*h
    Iz_beam = h*b**3 / 12
    Iy_beam = b*h**3 / 12
    J = 0 # Inercia torsional



    ops.geomTransf('Linear', 1, *[1,0,0])  # Transformación geométrica lineal
    ops.geomTransf('Linear', 2, *[0,0,1])  # Transformación geométrica lineal


    ## Columnas
    ops.element('elasticBeamColumn', 1, 1, 5, A_col, E, G, J, Iy_col, Iz_col, 1)
    ops.element('elasticBeamColumn', 2, 2, 6, A_col, E, G, J, Iy_col, Iz_col, 1)
    ops.element('elasticBeamColumn', 3, 3, 7, A_col, E, G, J, Iy_col, Iz_col, 1)
    ops.element('elasticBeamColumn', 4, 4, 8, A_col, E, G, J, Iy_col, Iz_col, 1)




    # Vigas
    ops.element('elasticBeamColumn', 5, 5, 6, A_beam, E, G, J, Iy_beam, Iz_beam, 2)
    ops.element('elasticBeamColumn', 6, 6, 7, A_beam, E, G, J, Iy_beam, Iz_beam, 2)
    ops.element('elasticBeamColumn', 7, 7, 8, A_beam, E, G, J, Iy_beam, Iz_beam, 2)
    ops.element('elasticBeamColumn', 8, 5, 8, A_beam, E, G, J, Iy_beam, Iz_beam, 2)

    ops.fix(1,1,1,1,1,1,1)
    ops.fix(2,1,1,1,1,1,1)
    ops.fix(3,1,1,1,1,1,1)
    ops.fix(4,1,1,1,1,1,1)


    ele_shapes = {
        1: ['rect', [a,a]],
        2: ['rect', [a,a]],
        3: ['rect', [a,a]],
        4: ['rect', [a,a]],
        5: ['rect', [h,b]],
        6: ['rect', [h,b]],
        7: ['rect', [h,b]],
        8: ['rect', [h,b]]}

    DeadLosa = DeadLosa*kg/m**2  # Carga muerta de la losa
    Live = Live*kg/m**2  # Carga viva
    Acabados = Acabados*kg/m**2  # Carga de acabados
    Tabiquería  = Tabiquería*kg/m**2  # Carga de tabiquería


    PPLosa = (DeadLosa)*B*0.5
    PPbeam = ρ * A_beam   # Masa de la viga
    CV = (Live)*(B)*0.5
    PPAcabados = (Acabados+Tabiquería)*B*0.5

    q = 1.4*(PPLosa+PPbeam+PPAcabados) + 1.7*CV

    PPLosa1 = (DeadLosa)*0.8*m*0.5
    PPbeam1 = ρ * A_beam   # Masa de la viga
    CV1 = (Live)*(0.8*m)*0.5
    PPAcabados1 = (Acabados+Tabiquería)*0.8*m*0.5
    q1 = 1.4*(PPLosa1+PPbeam1+PPAcabados1) + 1.7*CV1



    ops.timeSeries('Constant',1)
    ops.pattern('Plain',1,1)

    # Carga distribuida en vigas
    ops.eleLoad("-ele", 5, '-type', '-beamUniform', 0, -q1, 0)  
    ops.eleLoad("-ele", 6, '-type', '-beamUniform', 0, -q1, 0)  
    ops.eleLoad("-ele", 7, '-type', '-beamUniform', 0, -q1, 0)  
    ops.eleLoad("-ele", 8, '-type', '-beamUniform', 0, -q1, 0)  


    ## Configuración del análisis
    ops.constraints('Transformation') 
    ops.numberer('RCM')
    ops.system('BandGeneral') 
    ops.test('NormDispIncr', 1e-6, 2)  
    ops.algorithm('Linear') 
    ops.integrator('LoadControl', 1.0)  
    ops.analysis('Static')  # Análisis estático
    ops.analyze(1)  # Ejecutar el análisis

    fuerzas = ops.eleResponse(5, 'force')
    V1 = fuerzas[2]
    V2 = -fuerzas[8]
    M1 = fuerzas[4]
    M2 = -fuerzas[10]

    # Crear un vector de posiciones x a lo largo de la viga
    x = np.linspace(0, L, 100)  # 100 puntos a lo largo de la viga

    # Distribución lineal de la fuerza cortante
    V = np.zeros_like(x)
    for i in range(len(x)):
        V[i] = (V2 - V1) / L * x[i] + V1  # Distribución lineal de la fuerza cortante

    # Calcular el momento flector a partir de la fuerza cortante
    momentos = np.zeros_like(x)
    momentos[0] = M1  # El momento en el primer extremo es M1

    # Cálculo del momento a lo largo de la viga por integración numérica
    for i in range(1, len(x)):
        # El momento en el siguiente punto se calcula sumando la contribución de la fuerza cortante
        # Se usa la fórmula de integración numérica (regla del trapecio)
        momentos[i] = momentos[i-1] + (V[i-1] + V[i]) / 2 * (x[i] - x[i-1])

    # Extraer los valores máximos y mínimos de los momentos
    M_max_pos = np.max(momentos[momentos > 0])  # Momento máximo positivo
    M_max_neg = np.min(momentos[momentos < 0])  # Momento máximo negativo

    # print(f'Momento máximo positivo: {M_max_pos:.2f} kg-m')
    # print(f'Momento máximo negativo: {M_max_neg:.2f} kg-m')

    # #Graficar la fuerza cortante y el momento flector
    # plt.figure(figsize=(12, 6))

    # #Gráfico de la fuerza cortante
    # plt.subplot(2, 1, 1)
    # plt.plot(x, V, label='Fuerza Cortante (V)', color='blue')
    # plt.title('Distribución de Fuerza Cortante y Momento Flector')
    # plt.xlabel('Posición a lo largo de la viga (m)')
    # plt.ylabel('Fuerza Cortante (kN)')
    # plt.grid()
    # plt.legend()

    # #Gráfico del momento flector con el eje Y invertido
    # plt.subplot(2, 1, 2)
    # plt.plot(x, momentos, label='Momento Flector (M)', color='red')
    # plt.axvline(L / 2, color='blue', linestyle='--', label="Centro de la viga")
    # plt.xlabel('Posición a lo largo de la viga (m)')
    # plt.ylabel('Momento Flector (kNm)')
    # plt.title('Distribución de Momentos Flectores a lo largo de la Viga')

    # # Invertir el eje Y para que los momentos negativos estén arriba
    # plt.gca().invert_yaxis()

    # plt.grid()
    # plt.legend()

    # plt.tight_layout()
    # plt.show()
    
    return M_max_pos, M_max_neg




