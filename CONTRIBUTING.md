# Contributing to GOLD

Thank you for your interest in **GOLD (General Objects Language Description)**! 🎉 GOLD was created by **Ionuț Mihalache** and is open to contributions from anyone: bug reports, ideas, documentation, examples or code.

By participating, you agree to follow our [Code of Conduct](CODE_OF_CONDUCT.md).

## Ways to contribute

- **Report a bug**: [open a bug report](https://github.com/ionut-mihalache/gold/issues/new/choose)
- **Suggest a feature**: [open a feature request](https://github.com/ionut-mihalache/gold/issues/new/choose)
- **Add support for a new target language**: Python, TypeScript, Java, Go, C/C++ and more
- **Extend the language**: new constructs beyond constants (enums, structures, …)
- **Improve the documentation**: README, tutorials, example `.gold` files
- **Add tests**: the project doesn't have an automated test suite yet
- **Fix bugs or improve the generator**

Looking for inspiration? See **[What can you build with GOLD?](doc/USE_CASES.md)** for use cases and project ideas.

Found a security issue? Please **don't** open a public issue. See [SECURITY.md](SECURITY.md).

## Before you start

- Search the [existing issues](https://github.com/ionut-mihalache/gold/issues) first.
- For larger changes, especially **changes to the language syntax** (the grammars in `grammars/`), open an issue to discuss the idea **before** writing code. Syntax changes affect every `.gold` file people have already written.
- Comment on an issue to say you're working on it, so effort isn't duplicated.

## Workflow

1. Fork the repository and clone your fork:

   ```bash
   git clone https://github.com/<your-username>/gold.git
   cd gold
   git remote add upstream https://github.com/ionut-mihalache/gold.git
   ```

2. Create a branch from an up-to-date `main`:

   ```bash
   git checkout main
   git pull upstream main
   git checkout -b fix/short-description
   ```

3. Make your changes, then build and test them. See the **[Development guide](doc/DEVELOPMENT.md)** for setup, build commands, testing and code conventions.

4. Commit using the project's format:

   ```
   [type](scope): Short summary in imperative mood
   ```

   Use `[new]` for new features, `[update]` for improvements or refactors and `[fix]` for bug fixes. The scope is optional. For example:

   ```
   [new](generator): Add Python code generation
   ```

5. Push your branch and open a pull request against `main` or other proper branch. The pull request template will guide you through the description.

A maintainer will review your PR. Being asked for changes is normal and part of the process. Push new commits to the same branch and the PR updates automatically.

## Key rules

- Edit the grammars in `grammars/*.g4`, **never** the generated files in `grammars/gen/` (they are not tracked by git).
- When you change a grammar, update `visitors/GOLDParserBaseVisitor.py`, the node classes and the README to match.
- A new target language needs changes in the lexer (`LANGUAGE` rule) **and** the generator (`visitors/GenerationVisitor.py`). See the development guide.
- Include an example `.gold` file and the expected generated output in your PR description.

## First contribution?

Good places to start:

- Write a short tutorial or add example `.gold` files with matching PHP/JS files
- Fix typos and improve explanations in the README
- Add a basic automated test (for example with `pytest`)
- Improve error messages for malformed `.gold` files

If you're not sure where to begin, open an issue and ask. No question is too small.

## License

By contributing, you agree that your contributions will be licensed under the project's license, **LGPL-2.1-or-later**. See [LICENSE](LICENSE).
