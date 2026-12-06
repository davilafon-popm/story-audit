# story-forge y story-audit: por separado, y mejor juntos

[English](integration.md) · Nuevo en story-forge 0.4.0 / story-audit 0.1.0

story-forge y story-audit viven en repositorios separados ([story-forge](https://github.com/davilafon-popm/story-forge), [story-audit](https://github.com/davilafon-popm/story-audit)). Puedes instalar uno, el otro o los dos; el marketplace de story-forge ofrece ambos, y story-audit tiene además el suyo (`/plugin marketplace add davilafon-popm/story-audit`).

| Quieres | Instala | Obtienes |
| --- | --- | --- |
| Redactar historias desde requerimientos y diseños | `story-forge` | Revisión de alcance, fuentes, imágenes del diseño, redacción, lint, publicación, retro de sprint |
| Auditar historias que ya tienes (escritas por cualquiera, con cualquier herramienta) | `story-audit` | Auditoría de historia, de funcionalidad entre sprints y de móvil contra web; puntajes, atribución de hallazgos de QA, informe |
| Ambas, con ciclo de aprendizaje | las dos | Las lecciones de la auditoría llegan a la siguiente historia que se redacta |

```
/plugin install story-forge --marketplace davilafon-popm/story-forge
/plugin install story-audit --marketplace davilafon-popm/story-forge
```

## Qué comparten

Tres cosas, todas opcionales y de tu equipo, no de un plugin:

1. **El perfil del equipo** (`story-forge.profile.yaml`). story-audit lee el mismo archivo. Las secciones que solo usa un plugin las ignora el otro.
2. **El catálogo de chequeos** (`reference/check-catalog.md`, idéntico en los dos repositorios): el lint de story-forge corre los chequeos de "borrador" y story-audit los corre todos, con los mismos identificadores.
3. **El registro de hallazgos**, uno por mercado (`markets[].findings`), con el formato de `reference/findings-format.md`. Los dos plugins llevan una copia idéntica de ese archivo y `tools/check_shared_contracts.py`, en cada repositorio, verifica que sigan iguales.

## El ciclo

1. story-audit (`sa-audit`) audita historias y revisiones de QA y agrega lecciones **candidatas** al registro. La retro (`sf-retro`) y el lint de story-forge también pueden agregarlas.
2. El Product Owner las aprueba o rechaza (`sa-findings`, o editando el registro).
3. Al redactar, el lector de fuentes de story-forge carga las lecciones **aprobadas** que aplican al mercado, canal y situación de la historia, más un resumen de las historias hermanas. El redactor las resuelve y las lista en una tabla "Hallazgos previos aplicados" (no se publica); el lint las verifica.
4. Una lección que se repite (`audit.promote_after`, 3 por defecto) se propone como regla de la base de conocimiento y como chequeo del lint, y sale del registro.

Sin registro, cada plugin funciona igual que antes.

## Con tu propio redactor

story-audit no necesita story-forge. Cualquier redactor (una persona, otro plugin, un prompt) cierra el ciclo si lee las lecciones aprobadas del registro antes de escribir. El formato es simple: una tabla en una página de la wiki o en un archivo markdown.

## Configuraciones de una empresa

Los datos de una empresa (sitios, claves de proyecto, ids de páginas, componentes, teléfonos) van en un perfil privado en tu carpeta de trabajo. Nunca se suben aquí; `.gitignore` excluye `*.profile.yaml`.
