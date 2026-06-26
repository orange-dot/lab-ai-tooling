import * as fs from 'fs';
import * as path from 'path';

/**
 * Appends the contents of process.stdin to a Markdown file.
 * Usage: some-command | npx ts-node src/append-run-log.ts --file /path/to/note.md
 */

async function main() {
    const args = process.argv.slice(2);
    const fileArgIndex = args.indexOf('--file');
    
    if (fileArgIndex === -1 || !args[fileArgIndex + 1]) {
        console.error('Error: --file argument is required.');
        process.exit(1);
    }

    const targetFile = path.resolve(args[fileArgIndex + 1]);

    if (!fs.existsSync(targetFile)) {
        console.error(`Error: File not found: ${targetFile}`);
        process.exit(1);
    }

    let input = '';
    process.stdin.on('data', (chunk) => {
        input += chunk.toString();
    });

    process.stdin.on('end', () => {
        if (!input.trim()) {
            console.log('No input provided to append.');
            return;
        }

        const logEntry = `\n\n### CLI Log (${new Date().toISOString()})\n\n\`\`\`\n${input.trim()}\n\`\`\`\n`;
        
        fs.appendFileSync(targetFile, logEntry);
        console.log(`Successfully appended log to ${targetFile}`);
    });
}

main().catch((err) => {
    console.error('Unhandled error:', err);
    process.exit(1);
});
