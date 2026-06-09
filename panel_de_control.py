from ursina import *

# --- INICIALIZACIÓN ---
app = Ursina()

# Opciones visuales
window.fps_counter.enabled = False
window.exit_button.visible = False

# Cámara
cam = EditorCamera()
cam.position = (0, 10, -30)

# --- DEFINICIÓN DE ENTIDADES ---
escala_cad = 0.05
rotacion_cad = (-90, 0, 0)
position_cad = (-2.5, 3.25, -2)

comodin = Entity(model='cube', color=color.clear, scale=(1, 1, 1), position=(0, 0, 0))

# --- CLASE ---
class PinzaTotal(Entity): 
    def __init__(self, padre, **kwargs):
        super().__init__(parent=padre, **kwargs)
        
        # Ahora usamos el nombre del archivo en 'model' y 'parent=self'
        self.parte_x = Entity(parent=self, model='atributo1.obj', color=color.red, scale=escala_cad, position=(-2.5, 9, -2), texture='white_cube')
        self.parte_y = Entity(parent=self, model='atributo2.obj', color=color.red, scale=escala_cad, position=(-3.5, 9.25, -1), texture='white_cube')
        self.parte_z = Entity(parent=self, model='atributo3.obj', color=color.red, scale=escala_cad, position=(-3.5, 9, -1.5), texture='white_cube')
        
        self.timer = 0
        self.retraso = 0.25

    def update(self):
        # La lógica de la pinza vive aquí dentro
        if held_keys['c'] or held_keys['v']:
            self.timer += time.dt
            if self.timer >= self.retraso:
                multiplicador = 1 if held_keys['c'] else -1
                self.parte_y.z += (10 * multiplicador) * time.dt
        else:
            self.timer = 0

# --- RESTO DE PIEZAS ---
base = Entity(
parent=comodin,
model="5. base.obj",
color=color.white,
scale=escala_cad,
position=position_cad,
rotation=rotacion_cad,
texture='white_cube'
)
base_brazo = Entity(
parent=comodin,
model="7. base brazo.obj",
color=color.red,
scale=escala_cad,
position=(-2.5, 5, -2),
rotation=(0, 0, 0),
texture='white_cube'
)
antebrazo = Entity(
parent=comodin,
model="6. antebrazo.obj",
color=color.blue,
scale=escala_cad,
position=(-3, 7, 0),
rotation=(60, -80, -120),
texture='white_cube'
)
brazo = Entity(
parent=comodin,
model="8. brazo.obj",
color=color.green,
scale=escala_cad,
position=(0, 8, 0),
rotation=rotacion_cad,
texture='white_cube'
)
cabina = Entity(
parent=comodin,
model="main_cabina.obj",
color=color.yellow,
scale=(0.4, 0.4, 0.4),
position=(0, 0, 0),
rotation=rotacion_cad,
texture='white_cube'
)

# --- LÓGICA ---
pinza1 = PinzaTotal(padre=comodin)
timer = 0
retraso = 0.25

def update():
    global timer
    velocidad = 10 * time.dt
    comodin.x += (held_keys['d'] - held_keys['a']) * velocidad

    # Lógica del brazo (excluyendo la pinza que ya se mueve sola)
    if held_keys['q'] or held_keys['e']:
        timer += time.dt
        if timer >= retraso:
            multiplicador = 1 if held_keys['q'] else -1
            base.rotation_y += (50 * multiplicador) * time.dt
            antebrazo.rotation_y += (50 * multiplicador) * time.dt
            base_brazo.rotation_y += (50 * multiplicador) * time.dt
    elif held_keys['t'] or held_keys['y']:
        timer += time.dt
        if timer >= retraso:
            multiplicador = 1 if held_keys['t'] else -1
            antebrazo.rotation_x += (50 * multiplicador) * time.dt
    else:
        timer = 0

app.run()
#1.0 08/06/2026 by DyFunFall
#1.1 08/06/2026 by DyFunFall - Se agregó la lógica de movimiento para la pinza y el brazo, con retrasos para evitar movimientos demasiado rápidos.