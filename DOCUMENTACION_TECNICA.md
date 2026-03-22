# Documentacion Tecnica

## 1. Introduccion

Este programa desarrolla una aplicacion en Python con OpenGL para representar un creeper 3D construido a partir de cubos unitarios. El objeto se muestra en una unica ventana dividida en cuatro `viewports`, cada uno con una configuracion de camara y proyeccion diferente. El objetivo principal es aplicar los conceptos de modelado geometrico, visualizacion desde distintos puntos de vista y uso de proyecciones en OpenGL.

El programa esta implementado en [main.py](./main.py) y sus dependencias se recogen en [requirements.txt](./requirements.txt).

## 2. Requisitos y ejecucion

Para ejecutar la aplicacion se necesita:

- Python 3.x
- PyOpenGL
- PyOpenGL-accelerate
- Una libreria GLUT o FreeGLUT disponible en el sistema

Instalacion:

```bash
pip install -r requirements.txt
```

Ejecucion:

```bash
python main.py
```

Si el comando `python` del sistema no apunta a una instalacion valida, puede lanzarse con una version concreta:

```bash
py -3.14 main.py
```

## 3. Estructura general de la solucion

La aplicacion se organiza en cuatro bloques:

1. Definicion de constantes globales, colores y configuracion de `viewports`.
2. Construccion del modelo del creeper.
3. Configuracion de proyecciones, camaras y transformaciones.
4. Inicializacion de OpenGL y gestion del bucle de dibujo con GLUT.

Esta separacion permite modificar la geometria del modelo sin afectar a la parte de visualizacion, y ajustar las vistas sin alterar la construccion del creeper.

## 4. Modelo geometrico

El creeper se construye mediante cubos de lado 1. La geometria se define siguiendo el sistema de ejes indicado en el enunciado:

- Eje `X`: ancho
- Eje `Y`: alto
- Eje `Z`: fondo

La construccion del modelo se realiza en la funcion [build_creeper()](./main.py#L108). El procedimiento es el siguiente:

- Se generan dos pies con dimensiones `8 x 6 x 4`, separados dos cubos en el eje `Z`.
- Se genera el cuerpo con dimensiones `8 x 12 x 4`, apoyado sobre los pies con un cubo de solapamiento.
- Se genera la cabeza con dimensiones `8 x 8 x 8`, centrada respecto al cuerpo.
- Se añade la cara sobre la parte frontal de la cabeza.

Para optimizar la construccion, el programa no rellena completamente cada volumen. En su lugar, usa ortoedros huecos, es decir, solo se dibujan los cubos que pertenecen a la superficie. Esta logica se implementa en [add_hollow_cuboid()](./main.py#L83) y reduce el numero total de cubos manteniendo la forma exterior del modelo.

Una vez creado el creeper, la geometria se recentra respecto al origen. Esto simplifica el uso posterior de camaras y transformaciones, ya que todas las vistas pueden tomar como referencia el centro del objeto en lugar de una esquina del modelo.

## 5. Representacion de la cara

La cara del creeper se construye en [add_face_details()](./main.py#L96). En lugar de modelarse como una textura, se representa mediante cubos negros colocados manualmente sobre la cara frontal de la cabeza.

La funcion utiliza un conjunto de coordenadas bidimensionales `(px, py)` que indican la posicion de cada cubo negro dentro del frontal de la cabeza. A partir de esas coordenadas, cada cubo se inserta en el modelo con:

```python
add_cube(store, x0 + px, y0 + py, z_front, BLACK)
```

Este enfoque tiene dos ventajas:

- La cara forma parte de la propia geometria del objeto.
- Resulta facil modificarla moviendo, añadiendo o eliminando cubos del patron.

## 6. Gestion del color

La aplicacion utiliza una paleta de verdes definida en [main.py](./main.py#L52) para el cuerpo del creeper y el color `BLACK` para la cara.

La asignacion de verdes se realiza con dos funciones:

- [stable_hash()](./main.py#L70), que genera un valor entero determinista a partir de la posicion del cubo.
- [cube_color()](./main.py#L74), que usa ese valor como semilla para seleccionar un verde de la paleta.

Esto permite conseguir una distribucion de colores pseudoaleatoria, pero estable entre ejecuciones. Es decir, el modelo mantiene siempre el mismo aspecto visual sin necesidad de guardar texturas ni datos externos.

## 7. Dibujo del cubo y del creeper

La primitiva grafica basica es el cubo unitario definido en [color_cube()](./main.py#L138). Esta funcion dibuja un cubo centrado en el origen mediante seis caras cuadradas (`GL_QUADS`) y aplica un color uniforme a todas ellas.

El dibujo del creeper completo se realiza en [draw_creeper()](./main.py#L167). La lista global `CUBES` contiene todos los cubos del modelo, cada uno con su posicion y color. Para cada elemento:

1. Se guarda la matriz actual.
2. Se traslada al punto del cubo.
3. Se dibuja el cubo unitario.
4. Se restaura la matriz.

De este modo, el programa reutiliza una sola definicion geometrica de cubo y la replica tantas veces como sea necesario.

## 8. Proyecciones y camaras

La configuracion de visualizacion se divide en dos partes:

- La proyeccion, definida en [set_projection()](./main.py#L198)
- La camara, definida en [set_camera()](./main.py#L214)

El programa contempla dos tipos principales de proyeccion:

- Proyeccion ortografica, aplicada mediante [apply_ortho()](./main.py#L175)
- Proyeccion en perspectiva, aplicada mediante `gluPerspective`

Tambien existe una funcion [apply_cabinet_projection()](./main.py#L187) para generar una proyeccion oblicua tipo gabinete mediante una matriz de cizalla, aunque en la configuracion final actual no se usa en los `viewports` activos.

Las camaras se configuran con `gluLookAt`, lo que permite definir distintas vistas del mismo modelo sin modificar su geometria base. En la implementacion actual se usan cuatro vistas:

- `soft_perspective`: vista superior en perspectiva suave
- `front`: vista frontal
- `right`: vista lateral derecha
- `perspective`: perspectiva mas diagonal

## 9. Distribucion en viewports

La ventana se divide en cuatro cuadrantes, definidos en la constante [VIEWPORTS](./main.py#L62). Cada entrada almacena:

- coordenada horizontal normalizada
- coordenada vertical normalizada
- tipo de vista

En la funcion [display()](./main.py#L262) se recorre esta estructura y para cada viewport se llama a [render_viewport()](./main.py#L251), que realiza:

1. Configuracion del area de dibujo con `glViewport`
2. Calculo del `aspect ratio`
3. Seleccion de la proyeccion
4. Configuracion de la camara
5. Aplicacion de transformaciones del modelo
6. Dibujo del creeper

Este diseño permite reutilizar la misma geometria del objeto en varias vistas independientes dentro de una unica ventana.

## 10. Transformaciones del modelo

Aunque el creeper se construye una sola vez, cada viewport puede aplicar pequeños ajustes en traslacion o rotacion. Esta logica se concentra en [apply_model_transform()](./main.py#L230).

Su finalidad es adaptar la posicion del objeto al encuadre concreto de cada vista. Por ejemplo:

- desplazar ligeramente el creeper hacia arriba o abajo
- aplicar una rotacion sobre el eje `Y`
- corregir la orientacion visual en un viewport concreto

Estas transformaciones afectan solo a la representacion en pantalla, no a la geometria original almacenada en `CUBES`.

## 11. Inicializacion y bucle principal

La preparacion de OpenGL se realiza en [init_gl()](./main.py#L287), donde se configura:

- color de fondo blanco
- test de profundidad
- `polygon offset`

El `polygon offset` ayuda a evitar artefactos visuales cuando varias caras quedan muy proximas en pantalla.

La funcion [main()](./main.py#L294) constituye el punto de arranque del programa. Su secuencia es:

1. Construir el modelo con `build_creeper()`
2. Inicializar GLUT
3. Crear la ventana
4. Registrar las funciones de callback
5. Entrar en el bucle principal con `glutMainLoop()`

Ademas, [reshape()](./main.py#L275) adapta el render cuando cambia el tamaño de la ventana y [timer()](./main.py#L282) solicita redibujos periodicos para mantener la actualizacion de la escena.

## 12. Decisiones de diseño

Las decisiones tecnicas mas relevantes del programa son:

- Modelado procedural a partir de cubos unitarios.
- Uso de ortoedros huecos para reducir geometria.
- Colores pseudoaleatorios deterministas para mejorar el aspecto visual.
- Separacion clara entre construccion del modelo y configuracion de vistas.
- Reutilizacion de una unica geometria base de cubo para dibujar todo el objeto.

Estas decisiones hacen que el programa sea facil de mantener y de ajustar. Cambiar la forma del creeper, la cara, los colores o las camaras no requiere reescribir toda la aplicacion.

## 13. Limitaciones y mejoras posibles

La aplicacion cumple el objetivo de representar el creeper en varias vistas, pero presenta algunas limitaciones:

- No incorpora interaccion por teclado o raton.
- No usa iluminacion ni materiales avanzados.
- No emplea texturas; el detalle visual depende unicamente de colores por cubo.
- Algunos ajustes de encuadre se realizan manualmente para cada viewport.

Como mejoras futuras, se podria:

- añadir controles interactivos de camara
- parametrizar las dimensiones del modelo
- externalizar la configuracion visual a un archivo

## 14. Conclusiones

El programa implementa correctamente un modelo 3D de un creeper usando OpenGL inmediato y una construccion basada en cubos unitarios. La solucion esta estructurada de forma modular, lo que permite separar la geometria, los colores, las proyecciones y las camaras. Gracias a esta organizacion, el sistema resulta adecuado tanto para cumplir los objetivos de la actividad como para realizar ajustes posteriores sobre el modelo y sus vistas.
