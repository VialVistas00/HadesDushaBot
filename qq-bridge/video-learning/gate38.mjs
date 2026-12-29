import {rejectedCards} from '../../src/v38-card-gate.js';
import fs from 'node:fs';
console.log(JSON.stringify(rejectedCards(JSON.parse(fs.readFileSync(0,'utf8')))));
