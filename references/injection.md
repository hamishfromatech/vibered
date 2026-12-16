# Injection (SQLi & friends)

**What it is.** Unsanitised user input reaching a query builder, raw SQL, shell, or template engine: string-concatenated SQL, `$queryRawUnsafe`, `exec(`, template injection. In vibe-coded apps the classic is a search endpoint doing `LIKE '%' || q || '%'` via string interpolation.

**How to spot it.**
- Raw/unsafe query APIs: `queryRawUnsafe`, `$executeRawUnsafe`, `sequelize.query` with interpolation, `pg` `client.query(` + template string with `${req.`, `knex.raw`.
- String concatenation of `req.query`, `req.params`, `req.body` into SQL.
- Shelling out: `exec(`, `execSync(`, `spawn(` with user input.
- No parameterisation/ORM escaping on the path.

**Evidence to demand.**
- File:line of the concatenation.
- A reproducible probe (e.g. `?q=' OR '1'='1` / `' UNION SELECT ...`) showing altered behaviour (extra rows, error oracle, or timing delta). Keep payloads minimal and non-destructive.

**Fix pattern.** Parameterised queries or the ORM's safe API (`$queryRaw` with tagged template, prepared statements); allow-list and escape for LIKE patterns; never interpolate input into shell commands; least-privilege DB role.

**Default severity: Critical** for SQLi on data-bearing tables; **High** otherwise.
