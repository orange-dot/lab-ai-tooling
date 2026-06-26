import * as fs from 'fs';
import * as path from 'path';

/**
 * Creates a new Obsidian Decision note with YAML frontmatter.
 * Usage: npx ts-node src/create-decision-note.ts --dir /path/to/decisions --title "My Decision"
 */

async function main() {
    const args = process.argv.slice(2);
    const dirArgIndex = args.indexOf('--dir');
    const titleArgIndex = args.indexOf('--title');

    if (dirArgIndex === -1 || !args[dirArgIndex + 1]) {
        console.error('Error: --dir argument is required.');
        process.exit(1);
    }

    if (titleArgIndex === -1 || !args[titleArgIndex + 1]) {
        console.error('Error: --title argument is required.');
        process.exit(1);
    }

    const targetDir = path.resolve(args[dirArgIndex + 1]);
    const title = args[titleArgIndex + 1];
    const fileName = `${title.toLowerCase().replace(/[^a-z0-9]+/g, '-')}.md`;
    const filePath = path.join(targetDir, fileName);

    if (fs.existsSync(filePath)) {
        console.error(`Error: File already exists: ${filePath}`);
        process.exit(1);
    }

    if (!fs.existsSync(targetDir)) {
        fs.mkdirSync(targetDir, { recursive: true });
    }

    const frontmatter = `---
type: decision
title: "${title}"
status: proposed
date: ${new Date().toISOString().split('T')[0]}
tags: [decision, research]
---

# ${title}

## Context
<!-- What problem are we solving? -->

## Proposed Change
<!-- Describe the decision -->

## Rationale
<!-- Why this approach? -->

## Alternatives Considered
<!-- What else did we look at? -->

## Status
- [ ] Proposed
- [ ] Accepted
- [ ] Rejected
- [ ] Superseded
`;

    fs.writeFileSync(filePath, frontmatter);
    console.log(`Successfully created decision note: ${filePath}`);
}

main().catch((err) => {
    console.error('Unhandled error:', err);
    process.exit(1);
});
