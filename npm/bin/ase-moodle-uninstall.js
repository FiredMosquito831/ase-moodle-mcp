#!/usr/bin/env node
'use strict';

// npx -y ase-moodle-mcp uninstall <target> [--scope all|global|project]
require('../lib/run').launch('cli', ['uninstall', ...process.argv.slice(2)]);
