import * as fs from 'fs';
import * as path from 'path';

/**
 * Tails multiple log files and prints them with service-specific prefixes.
 * Usage: npx ts-node src/trace-logs.ts --services "diverter:path/to/d.log,flink:path/to/f.log"
 */

async function main() {
    const args = process.argv.slice(2);
    const servicesArgIndex = args.indexOf('--services');

    if (servicesArgIndex === -1 || !args[servicesArgIndex + 1]) {
        console.error('Error: --services argument is required. Format: "name1:path1,name2:path2"');
        process.exit(1);
    }

    const servicePairs = args[servicesArgIndex + 1].split(',');
    
    console.log(`\n🔍 Starting Cross-Stack Trace Visualizer...`);

    servicePairs.forEach(pair => {
        const [name, logPath] = pair.split(':');
        const absolutePath = path.resolve(logPath);

        if (!fs.existsSync(absolutePath)) {
            console.warn(`⚠️  Warning: Log file not found for [${name}]: ${absolutePath}`);
            return;
        }

        console.log(`📡 Monitoring [${name}] at ${absolutePath}`);

        // Simple tail implementation using fs.watch
        let fileSize = fs.statSync(absolutePath).size;
        
        fs.watch(absolutePath, (event) => {
            if (event === 'change') {
                const stats = fs.statSync(absolutePath);
                if (stats.size > fileSize) {
                    const stream = fs.createReadStream(absolutePath, {
                        start: fileSize,
                        end: stats.size
                    });
                    
                    stream.on('data', (chunk) => {
                        const lines = chunk.toString().trim().split('\n');
                        lines.forEach(line => {
                            console.log(`[${name.padEnd(10)}] | ${line}`);
                        });
                    });
                    
                    fileSize = stats.size;
                }
            }
        });
    });

    console.log(`\n(Press Ctrl+C to stop monitoring)\n`);
}

main().catch((err) => {
    console.error('Unhandled error:', err);
    process.exit(1);
});
