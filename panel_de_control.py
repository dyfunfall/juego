from ursina import *
from ursina.shaders import lit_with_shadows_shader
from panda3d.core import Filename

# =============================================================
# 1. CONFIGURACIÓN GLOBAL
# =============================================================
escala_cad = 0.05
rotacion_cad = (-90, 0, 0)
position_cad = (-2.5, 3.25, -2)
escala_pinza = 1

# =============================================================
# 2. INICIALIZACIÓN DE LA APP
# =============================================================
app = Ursina(title = "brazo robotico(created by yersy)")

# Forzado del nombre del programa
window.fps_counter.enabled = True  
window.exit_button.visible = False

cam = EditorCamera()
cam.position = (0, 10, -30)

_titulo_reforzado = False

# =============================================================
# 3. ENTORNO E ILUMINACIÓN (ALTO RENDIMIENTO Y CIELO AZUL)
# =============================================================
# Cielo Azul para el fondo
cielo = Sky(color=color.azure)

# Piso gigante para perspectiva (Con Shader para luces)
piso = Entity(
    model='plane',
    scale=(500, 10, 500),
    color=color.dark_gray,
    texture='white_cube',
    position=(0, 0, 0),
    shader=lit_with_shadows_shader
)

# Luces optimizadas
LuzAmbiental = AmbientLight(color=color.rgba(120, 120, 120, 255))
LuzDireccional = DirectionalLight(color=color.rgba(180, 180, 180, 255), direction=(1, -1, 1))

# =============================================================
# 4. CLASES (Piezas del robot con iluminación aplicada)
# =============================================================

class Comodin(Entity):
    def __init__(self, **kwargs):
        super().__init__(
            model='cube',
            color=color.clear,
            scale=(1, 1, 1),
            **kwargs
        )
        self.velocidad = 10

    def update(self):
        global _titulo_reforzado
        if not _titulo_reforzado:
            window.title = "brazo robotico"
            _titulo_reforzado = True

        self.x += (held_keys['d'] - held_keys['a']) * self.velocidad * time.dt


class Base(Entity):
    def __init__(self, padre, **kwargs):
        super().__init__(
            parent=padre,
            model="5. base.obj",
            color=color.white,
            scale=escala_cad,
            texture='white_cube',
            shader=lit_with_shadows_shader,
            **kwargs
        )


class Cabina(Entity):
    def __init__(self, padre, **kwargs):
        super().__init__(
            parent=padre,
            model="main_cabina.obj",
            color=color.yellow,
            scale=(0.4, 0.4, 0.4),
            texture='white_cube',
            shader=lit_with_shadows_shader,
            **kwargs
        )


class BaseBrazo(Entity):
    def __init__(self, padre, **kwargs):
        super().__init__(
            parent=padre,
            model="7. base brazo.obj",
            color=color.red,
            scale=escala_cad,
            texture='white_cube',
            shader=lit_with_shadows_shader,
            **kwargs
        )
        self.timer_rot = 0
        self.retraso_rot = 0.25

    def update(self):
        if held_keys['q'] or held_keys['e']:
            self.timer_rot += time.dt
            if self.timer_rot >= self.retraso_rot:
                multiplicador = 1 if held_keys['q'] else -1
                self.rotation_y += (50 * multiplicador) * time.dt
        else:
            self.timer_rot = 0


class Brazo(Entity):
    def __init__(self, padre, **kwargs):
        super().__init__(
            parent=padre,
            model="8. brazo.glb",
            color=color.green,
            scale=1,
            texture='white_cube',
            shader=lit_with_shadows_shader,
            **kwargs
        )
        self.timer_brazo = 0
        self.retraso_brazo = 0.25

        self.rot_min_z = -175
        self.rot_max_z = -70

    def update(self):
        global antebrazo
        
        limite_inferior_brazo = self.rot_min_z  # Por defecto -175

        # Si el antebrazo activó el Caso 1 (Bloqueo por tener más de 123° en valor absoluto)
        if 'antebrazo' in globals() and antebrazo.caso_elegido == 1:
            limite_inferior_brazo = -110  # Solo permitimos 10 grados más allá de -100

        if held_keys['u'] or held_keys['i']:
            self.timer_brazo += time.dt
            if self.timer_brazo >= self.retraso_brazo:
                multiplicador = 1 if held_keys['u'] else -1
                self.rotation_z += (50 * multiplicador) * time.dt
                self.rotation_z = clamp(self.rotation_z, limite_inferior_brazo, self.rot_max_z)
        else:
            self.timer_brazo = 0


class Antebrazo(Entity):
    def __init__(self, padre, **kwargs):
        super().__init__(
            parent=padre,
            model="6. antebrazo.glb",
            color=color.blue,
            scale=1,  
            texture='white_cube',
            shader=lit_with_shadows_shader,
            **kwargs
        )
        self.timer_antebrazo = 0
        self.retraso_antebrazo = 0.25

        self.decision_tomada = False
        self.caso_elegido = None
        self.rot_ideal_inicial = 0
        self.rot_ideal_final = 0
        self.t_anterior = 0

    def update(self):
        # Rango general de operación solicitado: de -175 a -80
        lim_min = -175
        lim_max = -80

        abs_rot_brazo = abs(self.parent.rotation_z)
        permitir_movimiento_manual = True

        # ¿El brazo pasó el umbral crítico de los 100 grados?
        if abs_rot_brazo >= 100:
            t = clamp((abs_rot_brazo - 100) / (175 - 100), 0, 1)

            # Tomar decisión única en el instante de cruzar la frontera de los 100
            if not self.decision_tomada:
                abs_rot_antebrazo = abs(self.rotation_z)
                
                if abs_rot_antebrazo >= 123:
                    self.caso_elegido = 1        # CASO DE BLOQUEO ESTRICTO (> 123)
                else:
                    self.caso_elegido = 2        # CASO MOVIMIENTO PROPORCIONAL A -80 (< 123)
                    self.rot_ideal_final = -80   
                
                self.decision_tomada = True
                self.rot_ideal_inicial = self.rotation_z
                self.t_anterior = 0 

            # --- EJECUCIÓN DE CASOS ---
            if self.caso_elegido == 1:
                # Bloqueo total: el antebrazo se congela en su ángulo actual
                lim_min = self.rotation_z
                lim_max = self.rotation_z
                permitir_movimiento_manual = False 
                
            elif self.caso_elegido == 2:
                # Movimiento proporcional: va de frente hacia los -80
                lim_min = lerp(-175, -90, t)  
                lim_max = -80

                # Arrastre automático guiado proporcional
                rot_ideal_actual = lerp(self.rot_ideal_inicial, self.rot_ideal_final, t)
                rot_ideal_prev = lerp(self.rot_ideal_inicial, self.rot_ideal_final, self.t_anterior)
                delta_arrastre = rot_ideal_actual - rot_ideal_prev
                self.rotation_z += delta_arrastre
                self.t_anterior = t

        else:
            # Volver a zona segura reestablece la memoria cinemática
            self.decision_tomada = False
            self.caso_elegido = None
            self.t_anterior = 0

        # Movimiento manual
        if permitir_movimiento_manual:
            if held_keys['t'] or held_keys['y']:
                self.timer_antebrazo += time.dt
                if self.timer_antebrazo >= self.retraso_antebrazo:
                    multiplicador = 1 if held_keys['t'] else -1
                    self.rotation_z += (50 * multiplicador) * time.dt
            else:
                self.timer_antebrazo = 0

        # Control estricto de límites geométricos
        self.rotation_z = clamp(self.rotation_z, lim_min, lim_max)


class PinzaTotal(Entity):
    def __init__(self, padre, **kwargs):
        super().__init__(parent=padre, **kwargs)

        self.parte_x = Entity(
            parent=self, model='atributo1.obj', color=color.red,
            scale=escala_pinza, position=(1.2 / escala_cad, -0.3 / escala_cad, 0.3 / escala_cad),
            rotation=(180, 0, 180), texture='white_cube', shader=lit_with_shadows_shader
        )
        self.parte_y = Entity(
            parent=self, model='atributo2.obj', color=color.red,
            scale=escala_pinza, position=(0, 0, 0),
            rotation=(0, 270, 0), texture='white_cube', shader=lit_with_shadows_shader
        )
        self.parte_z = Entity(
            parent=self, model='atributo3.obj', color=color.red,
            scale=escala_pinza, position=(0, 0, 0),
            rotation=(0, -90, 0), texture='white_cube', shader=lit_with_shadows_shader
        )

        self.timer_pinza = 0
        self.retraso_pinza = 0.25
        self.rangomax = 0
        self.rangomin = -0.8
        self.range = 0.2

    def update(self):
        if held_keys['c'] or held_keys['v']:
            self.timer_pinza += time.dt
            if self.timer_pinza >= self.retraso_pinza:
                multiplicador = 1 if held_keys['c'] else -1
                self.range += (1.2 * multiplicador) * time.dt

                if self.range >= self.rangomax:
                    self.range = self.rangomax
                elif self.range <= self.rangomin:
                    self.range = self.rangomin
                else:
                    self.parte_y.z += ((1.2 * multiplicador) * time.dt) / escala_cad
        else:
            self.timer_pinza = 0

# =============================================================
# 5. CREACIÓN DE INSTANCIAS (OBJETOS)
# =============================================================
comodin = Comodin(position=(0, 0, 0))

base = Base(padre=comodin, position=position_cad, rotation=rotacion_cad)
cabina = Cabina(padre=comodin, position=(0, 0, 0), rotation=rotacion_cad)
base_brazo = BaseBrazo(padre=comodin, position=(-2.5, 5, -2), rotation=(0, 0, 0))

brazo = Brazo(
    padre=base_brazo,
    position=(0, 20, 16),
    rotation=(0, 0, -100)
)

antebrazo = Antebrazo(
    padre=brazo,
    position=(4 / escala_cad, -0.02 / escala_cad, -0.5 / escala_cad),
    rotation=(0, 0, -100)
)

pinza1 = PinzaTotal(
    padre=antebrazo,
    position=(3.7 / escala_cad, -0.2 / escala_cad, 0),
    rotation=(0, 0, 180)
)

# =============================================================
# 6. ARRANQUE
# =============================================================
app.run()