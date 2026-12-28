/**
 * Test suite for Stockfish 19 engine integration.
 * Verifies:
 * 1. Engine UCI initialization (uci, isready, ucinewgame)
 * 2. 35+ alternating moves playing as White (AI as Black)
 * 3. 35+ alternating moves playing as Black (AI makes first move as White)
 * 4. Resilient move parsing and no hanging or freeze
 */

const path = require('path');
const { Chess } = require('../chess_module.js');

function createEngine(onMessage) {
  const enginePath = path.join(__dirname, '..', 'stockfish-19-lite-single.js');
  Object.keys(require.cache).forEach(key => {
    if (key.includes('stockfish')) delete require.cache[key];
  });
  const engineModule = require(enginePath);
  const engine = engineModule();
  if (typeof onMessage === 'function') {
    engine.listener = onMessage;
  }
  return engine;
}

function runGame(playerColor, maxMoves = 35) {
  return new Promise((resolve, reject) => {
    console.log(`\n--- Starting Test Game: Player is ${playerColor}, Jeevan Kundu is ${playerColor === 'w' ? 'Black' : 'White'} ---`);
    const chess = new Chess();
    let moveCount = 0;
    let turnTimeout = null;
    let searchStart = 0;
    const aiLatencies = [];

    const resetTurnTimeout = () => {
      if (turnTimeout) clearTimeout(turnTimeout);
      turnTimeout = setTimeout(() => {
        reject(new Error(`Engine timed out waiting for move ${moveCount + 1}!`));
      }, 5000); // 5 sec safety timeout (should take ~0.085s)
    };

    const sendSearch = (engine) => {
      const uciMoves = chess.history({ verbose: true }).map(m => m.from + m.to + (m.promotion || ''));
      setTimeout(() => {
        if (uciMoves.length > 0) {
          engine.processCommand('position startpos moves ' + uciMoves.join(' '));
        } else {
          engine.processCommand('position startpos');
        }
        searchStart = Date.now();
        resetTurnTimeout();
        engine.processCommand('go movetime 80');
      }, 0);
    };

    let isReady = false;
    let pendingFirstMove = playerColor === 'b';
    let initialized = false;

    const engine = createEngine((msg) => {
      if (msg === 'uciok') {
        setTimeout(() => {
          engine.processCommand('setoption name Skill Level value 20');
          engine.processCommand('setoption name Hash value 32');
          engine.processCommand('setoption name Move Overhead value 0');
          engine.processCommand('isready');
        }, 0);
      } else if (msg === 'readyok') {
        if (!initialized) {
          initialized = true;
          setTimeout(() => {
            engine.processCommand('ucinewgame');
            engine.processCommand('isready');
          }, 0);
          return;
        }
        isReady = true;
        if (pendingFirstMove) {
          pendingFirstMove = false;
          sendSearch(engine);
        } else if (playerColor === 'w' && moveCount === 1) {
          sendSearch(engine);
        }
      }
      if (msg.startsWith('bestmove')) {
        if (turnTimeout) clearTimeout(turnTimeout);
        const latency = Date.now() - searchStart;
        aiLatencies.push(latency);
        const parts = msg.split(' ');
        const moveStr = parts[1];
        if (!moveStr || moveStr === '(none)') {
          console.log(`Game ended or no move: ${moveStr}`);
          engine.terminate();
          return resolve({ success: true, moves: moveCount, aiLatencies });
        }

        const from = moveStr.slice(0, 2);
        const to = moveStr.slice(2, 4);
        const promotion = moveStr.length > 4 ? moveStr[4] : undefined;
        const res = chess.move({ from, to, promotion });
        if (!res) {
          engine.terminate();
          return reject(new Error(`Engine made illegal move: ${moveStr} in position ${chess.fen()}`));
        }

        moveCount++;
        console.log(`Move ${moveCount} [${res.color.toUpperCase()}]: ${res.san} (${latency}ms)`);

        if (chess.isGameOver() || moveCount >= maxMoves) {
          console.log(`Game finished at move ${moveCount}. Game over: ${chess.isGameOver()}`);
          engine.terminate();
          return resolve({ success: true, moves: moveCount, aiLatencies });
        }

        // Now if it is player's turn to simulate a move:
        if (chess.turn() === playerColor) {
          const legalMoves = chess.moves({ verbose: true });
          if (legalMoves.length === 0) {
            engine.terminate();
            return resolve({ success: true, moves: moveCount, aiLatencies });
          }
          const playerMove = legalMoves[Math.floor(legalMoves.length / 2)];
          chess.move(playerMove);
          moveCount++;
          console.log(`Move ${moveCount} [Player ${playerColor.toUpperCase()}]: ${playerMove.san}`);

          if (chess.isGameOver() || moveCount >= maxMoves) {
            console.log(`Game reached move limit or ended at move ${moveCount}.`);
            engine.terminate();
            return resolve({ success: true, moves: moveCount, aiLatencies });
          }

          sendSearch(engine);
        }
      }
    });

    engine.processCommand('uci');

    if (playerColor === 'w') {
      const moves = chess.moves({ verbose: true });
      const firstMove = moves.find(m => m.san === 'e4') || moves[0];
      chess.move(firstMove);
      moveCount++;
      console.log(`Move ${moveCount} [Player W]: ${firstMove.san}`);
    }
  });
}

async function runTests() {
  try {
    console.log('====================================================');
    console.log(' RUNNING STOCKFISH 19 AUTOMATED TESTS');
    console.log('====================================================');
    const res1 = await runGame('w', 35);
    const avg1 = (res1.aiLatencies.reduce((a, b) => a + b, 0) / res1.aiLatencies.length).toFixed(1);
    console.log(`Game 1 (Player White) PASSED with ${res1.moves} consecutive moves! Avg AI time: ${avg1}ms`);

    const res2 = await runGame('b', 35);
    const avg2 = (res2.aiLatencies.reduce((a, b) => a + b, 0) / res2.aiLatencies.length).toFixed(1);
    console.log(`Game 2 (Player Black, AI first move) PASSED with ${res2.moves} consecutive moves! Avg AI time: ${avg2}ms`);

    console.log('\n====================================================');
    console.log(' ALL STOCKFISH 19 ENGINE TESTS PASSED SUCCESSFULLY! ');
    console.log('====================================================');
    process.exit(0);
  } catch (err) {
    console.error('\nTEST FAILED:', err);
    process.exit(1);
  }
}

runTests();
