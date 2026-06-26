# /mamut-map

Resolve Mamut program vocabulary to concrete repo paths.

## Usage

```
/mamut-map <term>
```

`<term>` examples: `EPM1`, `EPM2`, `Mamut EPM`, `mamut-music-os`,
`mamut-platform`, `PC4`, `mioXM`, `AG03`, `Horizont`, `Pec`, `Baklja`,
`Gravitacija`, `PC4 Microkit Studio`.

## Behavior

1. Dispatch to the `mamut-program-map` skill.
2. For concrete repo terms, return the canonical fork and/or workspace
   path(s).
3. For concepts that span multiple repos (e.g. `Mamut EPM`), return the
   set.
4. For rig or identity terms (PC4, mioXM, Horizont), return a one-line
   definition plus where the term is declared in source.

## Examples

- `/mamut-map EPM2` →
  `workspace/systems/mamit-sint-hw-remote-up-21-4` (note the `mamit`
  typo — intentional).
- `/mamut-map Mamut EPM` → program concept spanning
  `mamut-sint-sw` (EPM1) + `mamit-sint-hw` (EPM2).
- `/mamut-map mamut-platform` → reminder that fork and workspace
  snapshots share only the name, not the tree.

## See also

- `mamut-program-map` skill.
- `studio-live-bridge-review` for design reviews once vocabulary is
  resolved.
