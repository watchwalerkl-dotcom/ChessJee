/**
 * Verification script checking all application requirements from the prompt.
 */
const fs = require('fs');
const path = require('path');

function assert(condition, message) {
  if (!condition) {
    console.error(`FAILED: ${message}`);
    process.exit(1);
  }
}

console.log('====================================================');
console.log(' VERIFYING PROJECT ASSETS & PROMPT REQUIREMENTS');
console.log('====================================================');

// 1. Check index.html
const indexPath = path.join(__dirname, '..', 'index.html');
assert(fs.existsSync(indexPath), 'index.html is missing!');
const indexHtml = fs.readFileSync(indexPath, 'utf8');
assert(indexHtml.length > 50000, 'index.html appears incomplete or too small');
console.log(`✓ index.html exists (${indexHtml.length} bytes)`);

// 2. Check Stockfish 19 engine files
const sfJs = path.join(__dirname, '..', 'stockfish-19-lite-single.js');
const sfWasm = path.join(__dirname, '..', 'stockfish-19-lite-single.wasm');
const sfAsm = path.join(__dirname, '..', 'stockfish-19-asm.js');

assert(fs.existsSync(sfJs), 'stockfish-19-lite-single.js is missing!');
assert(fs.existsSync(sfWasm), 'stockfish-19-lite-single.wasm is missing!');
assert(fs.existsSync(sfAsm), 'stockfish-19-asm.js is missing!');

console.log(`✓ stockfish-19-lite-single.js exists (${fs.statSync(sfJs).size} bytes)`);
console.log(`✓ stockfish-19-lite-single.wasm exists (${fs.statSync(sfWasm).size} bytes)`);
console.log(`✓ stockfish-19-asm.js exists (${fs.statSync(sfAsm).size} bytes)`);

// 3. Check exact welcome and result texts
assert(indexHtml.includes('"You think you can defeat Jeevan 🤣, Good luck."'), 'Welcome text missing or incorrect!');
assert(indexHtml.includes('Congratulations! You defeated Jeevan Kundu!'), 'User win text missing or incorrect!');
assert(indexHtml.includes('HAHA! Khelna sikh le 100 elo ke bot 🤣'), 'Jeevan win text missing or incorrect!');
assert(indexHtml.includes("Well played! It's a draw."), 'Draw text missing or incorrect!');
console.log('✓ All exact welcome & game completion strings verified!');

// 4. Check opponent name
assert(indexHtml.includes('Jeevan Kundu'), 'Opponent name Jeevan Kundu missing!');
console.log('✓ Opponent name "Jeevan Kundu" verified');

// 5. Check Time Controls
const requiredControls = [
  '1+0', '1+1', '2+1',
  '3+0', '3+2', '5+0', '5+3',
  '10+0', '10+5', '15+10', '25+0',
  '30+0', '30+20', '60+0', '90+30', '120+0'
];
requiredControls.forEach(tc => {
  assert(indexHtml.includes(`'${tc}'`) || indexHtml.includes(`"${tc}"`), `Time control ${tc} missing!`);
});
console.log('✓ All 16 standard FIDE & Lichess time control presets verified');

// 6. Check Custom time control and Unlimited mode
assert(indexHtml.includes('custom-mins') && indexHtml.includes('custom-inc') && indexHtml.includes('custom-unlimited'), 'Custom time controls missing!');
console.log('✓ Custom time control & Unlimited mode verified');

// 7. Check Side selection
assert(indexHtml.includes('Play as White') && indexHtml.includes('Play as Black') && indexHtml.includes('Random Side'), 'Side options missing!');
console.log('✓ Side options (White, Black, Random) verified');

// 8. Check In-game buttons, Hint (4 per match) & Game Review feature
const requiredButtons = ['btn-new-game', 'btn-restart', 'btn-undo', 'btn-hint', 'btn-resign', 'btn-open-review', 'btn-start-game-review', 'btn-exit-review'];
requiredButtons.forEach(btnId => {
  assert(indexHtml.includes(btnId), `Button ${btnId} missing!`);
});
assert(!indexHtml.includes('btn-flip'), 'Flip Board button should be removed!');
assert(indexHtml.includes('hintsRemaining = 4') && indexHtml.includes('suggestBestMove'), 'Hint (4 per match) feature missing!');
assert(indexHtml.includes('GameReviewManager') && indexHtml.includes('review-eval-graph') && indexHtml.includes('eval-bar'), 'Game Review components missing!');
const bodyWithoutScripts = indexHtml.replace(/<script[\s\S]*?<\/script>/gi, '').replace(/<style[\s\S]*?<\/style>/gi, '');
assert(!bodyWithoutScripts.toLowerCase().includes('stockfish'), 'Visible UI HTML must not reveal Stockfish to the player!');
assert(!/\bai\b/i.test(bodyWithoutScripts), 'Visible UI HTML must not contain the word AI!');
assert(indexHtml.includes('renderMaterialStats') && indexHtml.includes('user-material-pill') && indexHtml.includes('opponent-material-pill'), 'Piece count & material points feature missing!');
assert(indexHtml.includes('buildMoveExplanation') && indexHtml.includes('renderCalcBox') && indexHtml.includes('coach-calc-box'), 'Game Review move explanations & calculations missing!');
assert(indexHtml.includes('1550 + Math.floor(Math.random() * 900)'), 'Bot 1.5s-2.5s pacing missing!');
assert(indexHtml.includes('jeevan-mascot-banner') && indexHtml.includes('JeevanMascotController') && indexHtml.includes('mascot-quote') && !indexHtml.includes('btn-mascot-roast') && !indexHtml.includes('mascot-mood-pill') && !/roast mode/i.test(indexHtml) && !indexHtml.includes('Watching You') && !indexHtml.includes('Watching Live'), 'Top Jeevan Kundu mascot verification failed!');
console.log('✓ In-game controls, Hint (4/4), Game Review + Calculations, Piece/Points Counter, Mascot, 1.5-2.5s pacing & hidden engine branding verified');

// 9. Check server.py and start.bat
const serverPy = path.join(__dirname, '..', 'server.py');
const startBat = path.join(__dirname, '..', 'start.bat');
assert(fs.existsSync(serverPy), 'server.py is missing!');
assert(fs.existsSync(startBat), 'start.bat is missing!');
console.log('✓ Launcher scripts server.py & start.bat verified');

console.log('\n====================================================');
console.log(' ALL ASSET & SPECIFICATION CHECKS PASSED (100%)');
console.log('====================================================');
