# E14 Red vectorial de desarrollo

## Producto y método

Se entregan GeoPackages para trails y paths, con capas nodos Point y aristas LineString en EPSG:32719. Se contraen cadenas de grado 2 del grafo de píxeles; se preservan todos los arcos, ciclos, bifurcaciones y nodos aislados. Se evita una diagonal cuando existe una conexión ortogonal alternativa, igual que en el cálculo de longitudes del evaluador.

## Control de conservación

| Prompt | Nodos | Aristas | Componentes | Longitud m | Diferencia de longitud m |
| --- | --- | --- | --- | --- | --- |
| trails | 198 | 169 | 33 | 14401.975 | 0.000 |
| paths | 532 | 499 | 67 | 21387.730 | 0.000 |


Las diferencias de longitud son del orden del redondeo numérico y todos los arcos del grafo fuente aparecen en las líneas. Los píxeles aislados se representan como nodos grado 0, sin fabricar una línea. La longitud vectorial no se identifica con ancho o área.

## Atributos y límites

Cada arista tiene ID, nodos de origen/destino, componente, longitud métrica, run_id y estado sin revisión experta. Cada nodo tiene grado, componente y procedencia. Los umbrales de SAM son parámetros de la corrida, no probabilidades calibradas de veracidad asignadas a cada arista.

El control verifica conectividad geométrica 2D del esqueleto. No certifica conectividad real, cruces a distinto nivel, exactitud posicional, acceso público o transitabilidad. No se reporta APLS contra un grafo auxiliar no revisado.

Archivos: cierre_v1/E14/trails/red.gpkg y cierre_v1/E14/paths/red.gpkg.
