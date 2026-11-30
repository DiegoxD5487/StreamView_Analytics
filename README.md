# StreamView Analytics · EFT

**Proyecto de Visualización de Datos · ADY1104**

El tablero, el informe y la presentación de defensa incorporan la retroalimentación del docente. El informe ejecutivo tiene fecha de entrega 02/12/2026.

- [Dashboard publicado en Streamlit](https://streamviewanalytics-we8fss6gsz576nvrktewem.streamlit.app/)
- [Presentación de defensa EFT con respaldo de la demo](presentacion/StreamView_EFT_Defensa.pptx)
- [Informe ejecutivo EFT en PDF](StreamView_EFT_Informe.pdf)
- [Informe ejecutivo EFT editable](StreamView_EFT_Informe.docx)

StreamView Analytics es un proyecto académico que busca transformar la información de un catálogo audiovisual en visualizaciones claras y útiles para la toma de decisiones.

En este caso asumimos el rol de un equipo de análisis que asesora a una plataforma de streaming ficticia. Nuestro objetivo es identificar patrones en su oferta de películas y series, comparar su popularidad y valoración, y proponer líneas de acción para las áreas de gerencia, contenidos y marketing.

La solución se desarrolló con **Python y Streamlit**, tomando como punto de partida el trabajo de preparación de datos y visualización realizado durante el semestre.

## ¿Qué problema buscamos resolver?

Un catálogo amplio no garantiza, por sí solo, que sus contenidos respondan a las prioridades del negocio. Para tomar mejores decisiones es necesario conocer qué géneros tienen mayor presencia, cómo se distribuyen los títulos por país, qué contenidos muestran mejores indicadores de popularidad y valoración, y qué límites tienen esas mediciones.

StreamView Analytics reúne estos antecedentes en un dashboard interactivo para apoyar tres preguntas:

- **Gerencia:** ¿cómo está compuesto el catálogo y qué aspectos conviene revisar?
- **Gestión de contenidos:** ¿qué géneros presentan oportunidades para profundizar el análisis de adquisición o curaduría?
- **Marketing:** ¿qué contenidos y segmentos podrían evaluarse para futuras acciones de promoción?

## Dashboard interactivo

El sitio está organizado en tres secciones:

### 1. Resumen Ejecutivo
Presenta los principales indicadores del catálogo, su distribución entre películas y series, y los géneros y países con mayor presencia. Permite observar cómo cambian estos resultados al aplicar filtros.

### 2. Potencial de contenido
Compara popularidad, valoración y presencia de los contenidos por género, idioma y país. Incluye visualizaciones para detectar diferencias entre el tamaño de la oferta y el desempeño observado en los datos.

### 3. Decisiones estratégicas
Relaciona los hallazgos con posibles decisiones editoriales y criterios de comparación financiera de películas. También presenta consideraciones metodológicas, riesgos de interpretación y propuestas de mejora.

En las tres secciones se utilizan indicadores, filtros, gráficos interactivos y textos de apoyo orientados a explicar los resultados, no solo a mostrarlos.

## Datos y alcance del análisis

La base integrada contiene **31.991 títulos: 16.000 películas y 15.991 series**. Para preparar el conjunto de datos se trabajó con información descriptiva del catálogo, como género, país, idioma y año de estreno, además de popularidad, votaciones y datos financieros disponibles para películas.

Es importante considerar que:

- La **popularidad** y la **valoración** son indicadores presentes en el dataset; no representan reproducciones, tiempo de visualización ni retención real de suscriptores.
- Para las comparaciones por género y país se utiliza una **categoría principal por título**. Esto simplifica los gráficos, pero no refleja todas las categorías asociadas a cada obra.
- Los análisis financieros se limitan a películas con datos suficientes. La relación **recaudación/presupuesto** es un múltiplo bruto, no una medida de ganancias netas ni de rentabilidad de la plataforma.
- La vista de exploración incluye todos los géneros e idiomas informados de la selección desde el primer título. Las barras resumen hasta diez categorías por indicador y las tablas muestran el detalle completo. En la matriz editorial, los votos documentan el respaldo de la valoración.
- El selector, el mapa y las barras usan nombres de países en español. Los 373 títulos de Sci-Fi & Fantasy corresponden a series. La fuente clasifica por separado las películas de Science Fiction y Fantasy.

Por estas razones, las recomendaciones del dashboard se plantean como **orientaciones para la evaluación de alternativas**, no como decisiones automáticas ni resultados comerciales comprobados.

## Tecnologías utilizadas

- **Python y Pandas:** preparación, filtrado y análisis de datos.
- **Streamlit:** desarrollo de la aplicación web y sus controles interactivos.
- **Plotly:** construcción de los gráficos.
- **Git y GitHub:** organización y control de versiones del proyecto.

## Ejecutar el proyecto en Windows

Abre la carpeta `StreamView_Analytics` en Visual Studio Code. Desde su terminal, ejecuta los siguientes comandos:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Luego abre **http://localhost:8501** en el navegador.

Si ya tienes el entorno virtual creado y las dependencias instaladas, solo necesitas ejecutar el último comando.

Para validar los cálculos y los filtros desde la raíz del proyecto:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s pruebas -v
```

## Criterios de los indicadores del EFT

- La valoración usa notas entre 0 y 10 de títulos con más de cero votos. El resumen muestra la mediana, la media y el número de títulos que cumplen esa regla.
- El presupuesto mediano se calcula con películas con presupuesto positivo, incluidas las que carecen de recaudación. En el catálogo completo equivale a 10,5 millones de USD en 4.847 películas.
- La matriz compara cantidad de títulos y popularidad mediana por género con referencias calculadas dentro de los filtros activos. La cobertura y el volumen de votos acompañan la valoración. Si queda un solo género comparable, se muestra «Sin comparación». La etiqueta «Unknown» se conserva como caso para validar su clasificación.
- El contexto financiero exige presupuesto de al menos 1 millón, recaudación positiva y datos financieros válidos. El agregado divide la recaudación total por el presupuesto total. El mediano es el valor central de los múltiplos individuales.

## Organización de archivos

```text
StreamView_Analytics/
├── app.py                 # Interfaz, navegación y visualizaciones
├── analytics.py           # Análisis complementarios y criterios de comparación
├── core.py                # Lectura de datos, filtros e indicadores
├── budget.py              # Presupuesto mediano de producción
├── country_labels.py      # Nombres de países de la fuente en español
├── requirements.txt       # Dependencias de Python
├── README.md
├── StreamView_EFT_Informe.docx
├── StreamView_EFT_Informe.pdf
├── presentacion/
│   └── StreamView_EFT_Defensa.pptx
├── .streamlit/
│   └── config.toml        # Configuración de la aplicación
├── datos/
│   └── STREAMVIEW_POWERBI.csv
├── recursos/              # Logotipo, fondo e imágenes del proyecto
└── pruebas/               # Pruebas del procesamiento y análisis
```

## Contexto de la evaluación

Este proyecto forma parte del trabajo de la asignatura **Visualización de Datos (ADY1104)**. Su desarrollo considera las actividades de construcción de la solución (**EP5**) y su presentación y defensa (**EP6**).

El dashboard sirve como apoyo a la exposición y al análisis de resultados. El informe ejecutivo y la presentación formal complementan la solución, documentando las decisiones de diseño, los hallazgos, las limitaciones y las recomendaciones para StreamView Analytics.
