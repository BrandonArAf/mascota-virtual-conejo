# 🐰 Mascota Virtual (Conejo de Escritorio)

¡Bienvenido al proyecto de la Mascota Virtual! Este es un pequeño pero muy interactivo compañero de escritorio escrito en Python que vivirá en tu pantalla, caminará por tu barra de tareas y te hará compañía mientras trabajas o juegas.

## ✨ Características Principales

- **🐇 Paseo Libre:** El conejito saltará de lado a lado por tu pantalla y rebotará en los bordes de tu monitor, usando tu barra de tareas como piso gracias a su motor de gravedad suave.
- **🎯 Inteligencia de Persecución:** Cambia su modo de actuar con un clic derecho para que deje de estar libre y te empiece a seguir sin descanso hacia donde apuntes con tu ratón.
- **👯 Clonación Automática:** ¿Te sientes solo? Usa la opción "Crear Amigo" y mira cómo mágicamente aparece otro conejo compañero a su lado, multiplicando tu diversión.
- **🚫 Anti-Estorbos (System Tray):** Si en algún momento estorban tu trabajo, simplemente ve al icono del conejito en un menú oculto abajo a la derecha en Windows, y podrás elegir ocultarlos a todos temporalmente sin matar el programa.

## 📥 ¿Cómo jugar? (Para amigos y curiosos)

No necesitas instalar **NADA** en tu computadora ni saber cómo programar.

1. Simplemente dirígete a la carpeta `dist/` de este repositorio en la barra de arriba.
2. Descarga nuestro ejecutable nativo comprimido: **`MascotaVirtual.exe`**.
3. Ponlo en donde quieras, ¡dale doble clic y deja que empiece la magia!

*(Nota: Windows podría advertirte que es un archivo que tú descargaste de internet usando Defender; solo dale a "Más información" y "Ejecutar de todas formas").*

## 🛠 Para Desarrolladores (Código Fuente)

Si quieres forkear este proyecto para agregarle tus propios *sprites*, reprogramar sus velocidades o las físicas gravitacionales, eres muy libre de hacerlo.

### Instalación de dependencias
Sólo necesitas instalar la librería visual principal (que usamos en vez del anticuado `tkinter` para garantizarnos perfecta transparencia y suavidad PNG libre de bordes horribles).

```bash
pip install PyQt5
```

### Ejecutar Nativo Local:
```bash
python mascota_virtual_main.py
```

### Estructura Técnica:
Todo el núcleo del conejo está condensado limpiamente en un solo script principal. Las imágenes se manejan cargándose en cache local desde la ruta base `/frames/`.

Implementamos una Máquina de Estados (State Machine) modular a través del `PetManager`, lo cual permite instanciar objetos gráficos (`QLabel` heredados) como conejos simultáneos y manejarlos sin saturaciones multihilo, centralizando la destrucción visual desde la Bandeja del Sistema.

---
**🌟 Hecho para alegrarte el día (y el monitor). 🌟**
