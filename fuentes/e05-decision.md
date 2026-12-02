# Decisión E05

Se conserva trails, confianza 0,20 y máscara 0,50. La base tiene el mayor F1 observado (61,74 %) y se encuentra en el interior de la grilla: no se amplía el rango. Ninguna alternativa cumple +3 pp de cobertura con pérdida de concordancia no mayor a 2 pp. La promoción científica sigue pendiente de referencia revisada.

Las seis variantes nuevas tienen diferencias pareadas de F1 negativas con IC que excluyen cero bajo este bootstrap local; no se interpreta como superioridad universal de la base. Máscara 0,70 con confianza 0,20 permanece como alternativa próxima, con diferencia de F1 inconclusa ya registrada en E04.

La combinación 0,10/0,50 recupera 53,85 % de referencia frente a 47,21 % de la base, pero su concordancia cae a 17,85 % y acumula 78,87 km sin verificar. No se clasifica esa longitud como falsos positivos. La combinación 0,10/0,70 alcanza 49,78 % de cobertura y 55,02 % de concordancia, sin superar el criterio práctico.

La interacción depende de la configuración: el contraste de F1 para confianza 0,10 y máscara 0,70 es +26,09 pp, IC [17,35; 34,09]. Esto no significa superar la base: significa que el efecto de reducir confianza es menos desfavorable con máscara 0,70 que con 0,50.

El caché reproduce las 252 máscaras de control de E04 exactamente y conserva el anidamiento raster en ambos factores. Aun así, en confianza 0,10, la máscara 0,30 produce menor cobertura de ejes que 0,50. La cobertura después de esqueletizar no es monótona respecto del área de la máscara; corresponde estudiar esa etapa en E06.

Siguiente: E06, comparar resolución de ejes 0,5/1/2 m con cierre y filtro desactivados, manteniendo máscaras fijas y el protocolo de referencia. Conservar paths como comparador histórico y trails 0,20/0,50 como configuración provisional. La reserva no se evaluó.
