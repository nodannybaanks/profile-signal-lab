# Night Sector: diseño del experimento BEAT → FLOW

## Objetivo

Construir y demostrar una única pista original lofi/chillwave 8-bit cuya cadena completa sea:

```text
BEAT source
  → ejecución verificable
  → audio original + signal trace
  → programa FLOW derivado de la señal
  → ejecución en la VM FLOW real
  → ExecutionTrace
  → GIF renderizado exclusivamente desde esa traza
  → tarjeta pequeña en el GitHub Profile README
```

La primera entrega demuestra esta cadena de extremo a extremo. Una segunda pista queda fuera de alcance hasta que la primera esté publicada y verificada.

## Alcance y repositorios

- El laboratorio vivirá en el repositorio privado `DannyBaanks/profile-signal-lab`.
- El repositorio público `DannyBaanks/DannyBaanks` seguirá siendo público para conservar el Profile README.
- El repositorio privado contendrá fuentes, adaptadores, pruebas, trazas, manifiestos y herramientas de construcción.
- El repositorio público recibirá únicamente los assets finales necesarios y cambios mínimos a `README.md` y `README.en.md`.
- No habrá autoplay, servicios de reproducción externos, workflows ni dependencias remotas en tiempo de visualización.

## Identidad de la primera pista

- Nombre de la primera pista: **Night Sector**.
- Género general: lofi/chillwave 8-bit original.
- Duración objetivo: 16–24 segundos.
- Carácter: íntimo, contemplativo y nocturno.
- Tempo: relajado y estable.
- Material: motivo mínimo, bajo sencillo, silencios rítmicos y arpegios abiertos.
- Fuente sonora: onda cuadrada monofónica producida conforme a la semántica del PC speaker de BEAT.
- La pista no copiará melodías, progresiones reconocibles, estructura, samples, stems ni material derivado de canciones o artistas existentes.

BEAT no se presentará como una DAW ni se afirmará que produce batería polifónica, texturas sampleadas o capas simultáneas. La sensación lofi provendrá de ritmo, registro, articulación, arpegios monofónicos, cuantización del temporizador 8253 y una envolvente de corte mínima para evitar clics digitales accidentales.

## Arquitectura

### 1. Fuente BEAT

`tracks/night-sector/night-sector.beat` contendrá el programa completo y deberá:

- caber en el presupuesto del sector 4: máximo 511 bytes más NUL;
- terminar con `H`;
- usar únicamente instrucciones implementadas por el motor público BEAT;
- ser determinista y no requerir entrada de teclado;
- producir entre 16 y 24 segundos de audio;
- expresar un motivo propio mediante frecuencias, duraciones, pausas y arpegios monofónicos.

### 2. Ejecución y traza de señal

El laboratorio reutilizará o envolverá la semántica pública de `tools/beat_sim.py` sin alterar sus reglas del 8253. Un ejecutor instrumentado producirá simultáneamente:

- `night-sector.wav` — PCM mono, 16-bit, 44.1 kHz;
- `signal.trace.json` — eventos observados durante la ejecución;
- `beat.execution.json` — resumen de estado, terminación y presupuesto;
- hashes SHA-256 del source, WAV y trace.

Cada evento musical de `signal.trace.json` incluirá:

```json
{
  "index": 0,
  "ip": 0,
  "op": ".",
  "kind": "note",
  "requested_hz": 220,
  "actual_hz": 220.0336,
  "duration_seconds": 0.4394,
  "start_seconds": 0.0,
  "tempo_bpm": 100,
  "duration_code": 4
}
```

Los silencios usarán `kind: "rest"`, `requested_hz: 0` y `actual_hz: 0`. Los valores concretos procederán de la ejecución; el ejemplo sólo define el esquema.

### 3. Verificación del audio

El WAV será reanalizado después de generarse. La verificación comparará:

- duración total del WAV frente a la suma de eventos;
- frecuencias medidas frente a las frecuencias reales del 8253;
- orden de notas y silencios;
- terminación del programa;
- source de máximo 511 bytes;
- hashes reproducibles en una segunda construcción limpia.

La tolerancia de frecuencia será suficientemente estrecha para distinguir eventos vecinos y estará documentada en las pruebas. Una pista no pasa si sólo existe el archivo WAV: debe existir evidencia que conecte cada segmento con el evento BEAT correspondiente.

### 4. Compilador signal-to-FLOW

`signal_to_flow.py` transformará exclusivamente `signal.trace.json` en un programa PNG válido para FLOW. No leerá el WAV para inventar efectos adicionales.

Mapeo conceptual:

- tiempo acumulado → coordenada horizontal y progresión de partículas;
- frecuencia real normalizada → coordenada vertical;
- duración → longitud/intensidad del campo;
- nota → spawn/movimiento/trace;
- silencio → región de baja energía o pausa espacial;
- cambios de registro → giro;
- límites de frase → split o cambio de color cuando la semántica FLOW lo permita.

El compilador producirá `program.flow.png` y `mapping.manifest.json`. El manifiesto registrará, para cada evento BEAT, las celdas o regiones FLOW derivadas. El mismo trace de señal debe producir bytes PNG y manifiesto idénticos.

### 5. Ejecución FLOW

`program.flow.png` será ejecutado mediante la VM FLOW pública real, no por un renderer paralelo. Se generarán:

- `flow.execution.trace.json` mediante `flow.runtime.run_program`;
- un replay o segunda ejecución con proyección canónica idéntica;
- metadatos con hash del programa, seed y configuración.

El pipeline fallará si FLOW no produce eventos, si llega al límite de ticks sin una razón aceptada o si el replay diverge.

### 6. GIF derivado de la traza

El GIF será generado por un renderer FLOW que consuma únicamente `flow.execution.trace.json`. No consultará el WAV, el source BEAT ni archivos decorativos durante el render.

La composición será compacta y coherente con el perfil:

- fondo `#0d1117`;
- acento cyan `#22d3ee`;
- partículas y trails derivados de eventos reales;
- indicador discreto de tick y estado proveniente del propio `ExecutionTrace`;
- duración visual razonable y loop continuo;
- tamaño optimizado para GitHub sin sacrificar legibilidad.

No se dibujarán partículas, métricas o movimientos que no puedan vincularse al `ExecutionTrace` o al manifiesto de mapeo.

### 7. Manifiesto de procedencia

`provenance.json` conectará todos los artefactos:

```json
{
  "track": "night-sector",
  "beat_source_sha256": "...",
  "audio_sha256": "...",
  "signal_trace_sha256": "...",
  "flow_program_sha256": "...",
  "flow_trace_sha256": "...",
  "gif_sha256": "...",
  "beat_engine": "BEAT reference semantics",
  "flow_engine": "flow-0.1+trace-1",
  "seed": 42
}
```

Las pruebas recalcularán los hashes y rechazarán cualquier discrepancia.

## Tarjeta del Profile README

La sección será pequeña y bilingüe. Título propuesto: `Executable signal` / `Señal ejecutable`.

Contenido español:

```markdown
## Señal ejecutable

[![Night Sector — BEAT signal rendered through FLOW](./assets/signal/night-sector.gif)](./assets/signal/night-sector.wav)

**Night Sector** — lofi/chillwave 8-bit original.  
`BEAT → signal trace → FLOW VM → ExecutionTrace → GIF` · [▶ escuchar](./assets/signal/night-sector.wav)
```

La versión inglesa tendrá la traducción equivalente. No se añadirá una interfaz falsa con controles que GitHub no pueda operar. El GIF completo será clicable y existirá un enlace textual explícito para reproducir o abrir el WAV.

Assets públicos:

```text
assets/signal/night-sector.gif
assets/signal/night-sector.wav
```

No se publicarán source BEAT, trazas, compiladores, fixtures, manifiestos internos ni archivos del laboratorio en el repositorio del perfil.

## Manejo de fallos

- Si BEAT excede 511 bytes o no termina, no se generan artefactos públicos.
- Si el análisis WAV no concuerda con el signal trace, el pipeline falla.
- Si el compilador no es determinista, el pipeline falla.
- Si FLOW replay diverge, el GIF no se publica.
- Si el GIF no puede vincularse a la traza, se rechaza aunque sea visualmente atractivo.
- Si GitHub no reproduce WAV desde el enlace relativo de forma usable, se conservará el enlace de descarga/apertura y no se añadirá infraestructura externa automáticamente.
- Ningún fallo modifica el perfil público ni otros repositorios.

## Seguridad y privacidad

- `profile-signal-lab` será privado desde su creación remota.
- Los commits usarán `297375186+DannyBaanks@users.noreply.github.com`.
- No se copiará infraestructura privada de ISyCo.
- Las dependencias serán locales, fijadas y mínimas; FLOW y BEAT se obtendrán desde fuentes públicas verificables.
- No habrá tokens, rutas locales, correos personales ni secretos en artefactos o historial.
- Antes de publicar assets se escanearán tanto archivos como metadatos Git.

## Validación de aceptación

La primera pista sólo se considera demostrada si:

1. el programa BEAT mide como máximo 511 bytes y termina;
2. dos builds limpios producen hashes idénticos;
3. el WAV mide entre 16 y 24 segundos;
4. el análisis confirma frecuencias, orden y duraciones dentro de tolerancia;
5. cada región principal del programa FLOW tiene una entrada de procedencia desde la señal;
6. la VM FLOW real produce una traza no vacía;
7. el replay FLOW es canónicamente idéntico;
8. el renderer consume sólo la traza FLOW;
9. el GIF es legible en escritorio y móvil;
10. el audio se abre mediante el enlace público sin autoplay;
11. el perfil conserva su estructura bilingüe y su historial no expone correo privado;
12. el repositorio privado contiene fuentes/evidencia y el público sólo los dos assets finales más los READMEs.

## Fuera de alcance

- Segunda pista downtempo luminosa.
- Reproductor web interactivo o GitHub Pages.
- Polifonía real, samples, stems o emulación de una DAW.
- Autoplay.
- Copia o aproximación reconocible de obras existentes.
- Automatización periódica del perfil.
