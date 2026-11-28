# What can you build with GOLD?

Most applications today are written in **more than one language**: a JavaScript frontend and a PHP backend, a Python service and a TypeScript client, a C++ engine and a scripting layer. These parts have to agree on many shared values: limits, error codes, status values, API versions, event names. Usually those values are **copied by hand** into each language, and sooner or later the copies drift apart.

**GOLD** solves this. You **describe the shared values once**, in a `.gold` file, and GOLD **generates the code** for every language, inserting it between markers in your existing source files.

---

## A quick example

**`descriptions/shared.gold`**

```
% Shared limits and codes for the web app %
description shared {
    header {
        language php {
            files {
                [ "backend/config.php", GOLD_START, GOLD_END ];
            };
            types {
                constant = t<const>;
            };
        };
        language js {
            files {
                [ "frontend/config.js", GOLD_START, GOLD_END ];
            };
            types {
                constant = t<export const>;
            };
        };
    };
    body {
        constant MAX_UPLOAD_MB = v<25>;
        constant API_VERSION = v<"v2">;
        constant ERR_NOT_FOUND = v<404>;
    };
};
```

**`frontend/config.js`**, after running `python3 gold.py shared.gold`:

```js
// GOLD_START(shared)
export const MAX_UPLOAD_MB = 25;
export const API_VERSION = "v2";
export const ERR_NOT_FOUND = 404;
// GOLD_END(shared)
```

**`backend/config.php`** gets the same values:

```php
// GOLD_START(shared)
const MAX_UPLOAD_MB = 25;
const API_VERSION = "v2";
const ERR_NOT_FOUND = 404;
// GOLD_END(shared)
```

Change a value in the `.gold` file, run GOLD again, and **both** sides are updated. Code outside the markers is left untouched.

---

## Where GOLD helps today

GOLD currently supports **constants** for **PHP** and **JavaScript**. That already covers many everyday cases in web applications:

- **Validation rules** shared by the form (JS) and the server (PHP): maximum lengths, minimum ages, allowed file sizes
- **Error and status codes**, so the frontend shows the right message for each backend response
- **API versions and endpoint paths**
- **Business limits**: maximum items in a cart, pagination sizes, rate limits
- **Roles and permission names** checked on both sides
- **Event or message names** used by both the client and the server
- **Feature flags** that both the UI and the backend need to know about

## Where GOLD could go next

The idea behind GOLD goes well beyond PHP and JavaScript constants. With community help, it could cover:

### More languages

- **TypeScript** frontends with a **Python**, **Java**, **Go** or **C#** backend
- **Mobile apps** (Kotlin, Swift) that share constants with their server
- **C/C++** engines with a **Python** or **Lua** scripting layer
- **SQL**, for values that must also exist in the database (status codes, enum tables)

### More constructs

- **Enumerations**, such as order status (`PENDING`, `PAID`, `SHIPPED`) defined once for every language
- **Data structures / DTOs**: the shape of an API request or response, generated as a class or interface in each language
- **Error catalogues**: code, name and message together
- **Configuration schemas** shared by several services

### Tooling around GOLD

- A **CI check** that fails when a generated block is out of date with its `.gold` file
- **Editor support**: syntax highlighting for `.gold` files in VS Code or JetBrains IDEs
- A **pip-installable CLI** (`pip install gold-lang`, `gold generate`)
- A **watch mode** that regenerates code whenever a `.gold` file changes
- A **dry-run / diff mode** that shows what would change without writing files

---

## Projects the community could help build

| Project | Why it helps |
|---|---|
| **New target languages**, starting with TypeScript and Python | Opens GOLD to many more projects |
| **Enum support** in the grammar and generator | The most requested kind of shared definition after constants |
| **A test suite** with `pytest` | Makes it safe to add features |
| **Example projects**: a small PHP + JS app that uses GOLD | Shows newcomers the full workflow |
| **VS Code syntax highlighting** for `.gold` files | Makes writing descriptions more pleasant |
| **A CI "up to date" check** | Lets teams rely on GOLD in real projects |
| **Better error messages** with line numbers | Helps people fix their `.gold` files quickly |

If you build something with GOLD, big or small, **we'd love to hear about it!** Open an issue or a pull request to add your project to this page.

## Showcase

*Projects using GOLD will be listed here. Yours could be the first one!*
