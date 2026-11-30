#!/usr/bin/env node
'use strict';

// npx -y ase-moodle-mcp update <target> [--scope global|project] [--mode auto|plugin|mcp]
require('../lib/run').launch('cli', ['update', ...process.argv.slice(2)]);
