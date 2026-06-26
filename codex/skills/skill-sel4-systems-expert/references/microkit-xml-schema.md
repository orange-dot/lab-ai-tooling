# Microkit System XML Reference

The Microkit system is defined using an XML configuration file.

## Key Elements

### `<system>`
The root element.

### `<protection_domain>`
Defines an isolated execution context.
- `name`: Unique identifier.
- `priority`: Scheduling priority.
- `<program_image path="path/to/elf" />`: The executable to run.

### `<memory_region>`
Defines a block of physical memory.
- `name`: Unique identifier.
- `size`: Size in bytes (must be page-aligned).
- `phys_addr`: (Optional) Fixed physical address.

### `<map>`
Maps a memory region into a protection domain.
- `mr`: Name of the memory region.
- `vaddr`: Virtual address in the PD.
- `perms`: `r`, `w`, `x` (e.g., `rw`).
- `cached`: `true` or `false`.

### `<channel>`
Defines a communication path between PDs.
- `<pd name="pd_a" id="1" />`
- `<pd name="pd_b" id="2" />`

---

## Common Debugging (seL4/Microkit)
- **Mapping Failures:** Ensure virtual addresses don't overlap and physical addresses are page-aligned.
- **Capability Denied:** Check if the PD has a `<map>` or `<channel>` defined for the resource it's trying to access.
- **Priority Inversion:** Review the `priority` settings across all PDs.
