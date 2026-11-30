#!/usr/bin/env node
'use strict';

// npx -y ase-moodle-mcp install <target> [--scope global|project] [--mode auto|plugin|mcp]
// Numele binarului scurteaza comanda; argumentele ajung identice in CLI-ul Python.
require('../lib/run').launch('cli', ['install', ...process.argv.slice(2)]);
