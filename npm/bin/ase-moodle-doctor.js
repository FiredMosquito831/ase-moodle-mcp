#!/usr/bin/env node
'use strict';

// npx -y ase-moodle-mcp doctor [target]
require('../lib/run').launch('cli', ['doctor', ...process.argv.slice(2)]);
