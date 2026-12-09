# story-audit

[English](README.md) · Licencia: [Apache 2.0](LICENSE) · Estado: versión inicial (0.3.0) · Complemento: [story-forge](https://github.com/davilafon-popm/story-forge)

Audita la precisión y la efectividad de las historias de usuario, y devuelve lo aprendido a las siguientes historias.

| Nivel | Skill | Qué revisa |
| --- | --- | --- |
| Entrada | `sa-audit` | Elige nivel y alcance, ejecuta, puntúa y arma el informe |
| 1 · Historia | `sa-story` | Contradicciones dentro de la historia, pureza de canal, trazabilidad, verificabilidad, palabras vagas, lecciones aplicables |
| 2 · Funcionalidad en un canal | `sa-feature` | Huecos, solapes, elementos compartidos descritos distinto, alcance movido o perdido entre sprints, hallazgos de QA causados por historias |
| 3 · Entre canales | `sa-channels` | Mismas reglas de negocio en móvil y web; contradicción o diferencia aceptada |
| Ingesta de QA | `sa-qa` | Cada punto de QA en un registro, atribuido a una causa, con las historias por reauditar |
| Ciclo de aprendizaje | `sa-findings` | Registro de hallazgos: candidatas, aprobación, promoción a reglas y controles, retiro, tendencia |

## Instalar

Claude Code:

```
/plugin marketplace add davilafon-popm/story-audit
/plugin install story-audit@story-audit
```

También aparece en el marketplace de [story-forge](https://github.com/davilafon-popm/story-forge) (`/plugin install story-audit@story-forge`), que lo instala desde este repositorio.

Claude de escritorio o Cowork: descarga el repositorio como zip, renómbralo `story-audit.plugin` y agrégalo como plugin. Luego di "audita la historia ABC-123" o "¿qué envió QA?".

El perfil del equipo (sitios, proyectos, canales, convenciones de QA) se queda privado en tu carpeta de trabajo: copia `templates/profile.audit.template.yaml` o reutiliza el perfil de story-forge. Nunca lo subas aquí.

## Catálogo de controles, modo sombra y puntaje

- Todos los controles tienen ID estable (`reference/check-catalog.md`, Q-01 a Q-41). story-forge lleva una copia idéntica y su lint corre los controles de borrador con los mismos ID; `tools/check_shared_contracts.py` mantiene sincronizados los dos repositorios.
- `audit.mode: shadow` (por defecto hasta calibrar) solo escribe registros de auditoría e informes; nada va a la wiki, al registro de hallazgos ni al tracker.
- El puntaje es una fórmula fija: hallazgos agrupados por causa raíz, ponderados por severidad y repartidos según el tamaño de la historia. `scripts/score.py` también compara dos corridas (repetibilidad) y resume la efectividad.

## Parte del ecosistema de historias

story-audit es uno de tres plugins que funcionan solos y aprenden juntos: [story-forge](https://github.com/davilafon-popm/story-forge) redacta, story-audit revisa y [story-verify](https://github.com/davilafon-popm/story-verify) comprueba la app. Instala solo lo que tu escenario necesita. Comparten un perfil, una taxonomía de defectos (cada punto de QA lleva su código), el registro de hallazgos y un pequeño **resumen de aprendizaje** por mercado que el redactor lee primero. Detalle: [reference/ecosystem.md](reference/ecosystem.md).

## Funciona solo o con story-forge

Ver [docs/integration.es.md](docs/integration.es.md). No prueba el producto (eso lo hace QA) y nunca edita tickets.

Licencia: Apache 2.0. Autor: David Dávila.
