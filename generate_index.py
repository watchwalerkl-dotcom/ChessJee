import json
import os
import re

# Load the 12 cburnett SVG pieces
pieces_svg = json.load(open('pieces_svg.json', 'r', encoding='utf-8'))

# Style pieces uniformly:
# White pieces: Warm ivory (#fcf8ee) with dark espresso outline (#26201b)
# Black pieces: Deep espresso-charcoal (#26201b) with dark outline (#14110e) & warm cream details (#e5ddd0)
styled_pieces = {}
for p, svg in pieces_svg.items():
    s = svg.replace('<?xml version="1.0" encoding="UTF-8"?>', '')
    if p.startswith('w'):
        s = s.replace('fill="#fff"', 'fill="#fcf8ee"')
        s = s.replace('fill="#000"', 'fill="#26201b"')
        s = s.replace('stroke="#000"', 'stroke="#26201b"')
    else:
        # Ensure root shapes without explicit fill get #26201b instead of browser default #000
        s = s.replace('<path stroke="#000"', '<path fill="#26201b" stroke="#14110e"')
        s = s.replace('<g fill-rule="evenodd" stroke="#000"', '<g fill="#26201b" fill-rule="evenodd" stroke="#14110e"')
        s = s.replace('fill="#000"', 'fill="#26201b"')
        s = s.replace('fill="#ececec"', 'fill="#e5ddd0"')
        s = s.replace('stroke="#ececec"', 'stroke="#e5ddd0"')
        s = s.replace('fill="#fff"', 'fill="#e5ddd0"')
        s = s.replace('stroke="#000"', 'stroke="#14110e"')
    styled_pieces[p] = s

# Read the bundled chess.js module
chess_code = open('chess_module.js', 'r', encoding='utf-8').read()

html_content = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
  <title>Jeevan Kundu — The Ultimate Chess Bot</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800;900&family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
  <style>
    :root {{
      /* Soothing Warm Espresso, Sand & Champagne Gold Theme (Zero Green, Zero Purple) */
      --bg-main: #161412;
      --bg-panel: #211e1b;
      --bg-panel-hover: #2b2723;
      --bg-subtle: #2d2824;
      --border-subtle: #3d3630;
      --border-focus: #c89f68;

      /* Official FIDE Warm Tournament Wood Chessboard */
      --sq-light: #f0d9b5;
      --sq-dark: #b58863;
      --sq-highlight: rgba(232, 184, 90, 0.52);
      --sq-selected: rgba(212, 165, 85, 0.72);
      --sq-check: rgba(206, 72, 68, 0.85);
      --sq-legal-dot: rgba(38, 32, 27, 0.28);
      --sq-capture-ring: rgba(38, 32, 27, 0.34);

      --text-main: #f4efe8;
      --text-muted: #a69b8e;
      --text-accent: #dfc08d;
      --accent-gold: #c89f68;
      --accent-gold-hover: #d8b27c;
      --accent-gold-glow: rgba(200, 159, 104, 0.4);
      --accent-amber: #e5b85d;
      --accent-red: #df625c;

      --radius-sm: 6px;
      --radius-md: 12px;
      --radius-lg: 20px;
      --font-body: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      --font-serif: 'Cinzel', Georgia, serif;
      --shadow-sm: 0 2px 10px rgba(0, 0, 0, 0.35);
      --shadow-md: 0 8px 26px rgba(0, 0, 0, 0.48);
      --shadow-lg: 0 18px 48px rgba(0, 0, 0, 0.68);
    }}

    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      -webkit-tap-highlight-color: transparent;
    }}

    body {{
      background-color: var(--bg-main);
      color: var(--text-main);
      font-family: var(--font-body);
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      overflow-x: hidden;
      position: relative;
    }}

    /* ========================================================
       ANIMATED ATMOSPHERIC BACKGROUND (NO GREEN, NO PURPLE)
       ======================================================== */
    .ambient-bg {{
      position: fixed;
      inset: 0;
      z-index: 0;
      pointer-events: none;
      overflow: hidden;
      background:
        radial-gradient(circle at 20% 20%, rgba(200, 159, 104, 0.09) 0%, transparent 45%),
        radial-gradient(circle at 80% 80%, rgba(181, 136, 99, 0.08) 0%, transparent 45%),
        linear-gradient(160deg, #161412 0%, #1c1916 50%, #141210 100%);
    }}

    .ambient-grid {{
      position: absolute;
      inset: -50%;
      background-image:
        linear-gradient(45deg, rgba(240, 217, 181, 0.025) 25%, transparent 25%),
        linear-gradient(-45deg, rgba(240, 217, 181, 0.025) 25%, transparent 25%),
        linear-gradient(45deg, transparent 75%, rgba(240, 217, 181, 0.025) 75%),
        linear-gradient(-45deg, transparent 75%, rgba(240, 217, 181, 0.025) 75%);
      background-size: 96px 96px;
      background-position: 0 0, 0 48px, 48px -48px, -48px 0;
      opacity: 0.55;
      transform: perspective(900px) rotateX(48deg);
      animation: bgGridDrift 28s linear infinite;
    }}

    .ambient-orb {{
      position: absolute;
      border-radius: 50%;
      filter: blur(70px);
      opacity: 0.45;
      animation: orbFloat 16s ease-in-out infinite alternate;
    }}
    .orb-1 {{
      width: 380px;
      height: 380px;
      top: -80px;
      left: -60px;
      background: radial-gradient(circle, rgba(212, 175, 114, 0.25), transparent 70%);
    }}
    .orb-2 {{
      width: 440px;
      height: 440px;
      bottom: -120px;
      right: -80px;
      background: radial-gradient(circle, rgba(181, 136, 99, 0.24), transparent 70%);
      animation-delay: -7s;
      animation-duration: 20s;
    }}
    .orb-3 {{
      width: 260px;
      height: 260px;
      top: 45%;
      left: 55%;
      background: radial-gradient(circle, rgba(240, 217, 181, 0.12), transparent 70%);
      animation-delay: -3s;
      animation-duration: 14s;
    }}

    /* Floating dust motes */
    .motes-layer {{
      position: absolute;
      inset: 0;
    }}
    .mote {{
      position: absolute;
      width: 4px;
      height: 4px;
      border-radius: 50%;
      background: rgba(223, 192, 141, 0.55);
      box-shadow: 0 0 8px rgba(223, 192, 141, 0.7);
      animation: moteRise linear infinite;
      opacity: 0;
    }}

    /* Toast Notification */
    #toast-msg {{
      position: fixed;
      bottom: 24px;
      left: 50%;
      transform: translateX(-50%) translateY(20px);
      background: var(--bg-panel);
      border: 1px solid var(--accent-gold);
      color: var(--text-main);
      padding: 10px 20px;
      border-radius: var(--radius-md);
      font-size: 13px;
      font-weight: 500;
      box-shadow: var(--shadow-md);
      z-index: 1100;
      opacity: 0;
      pointer-events: none;
      transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
    }}
    #toast-msg.visible {{
      opacity: 1;
      transform: translateX(-50%) translateY(0);
    }}

    /* Diagnostic Alert Banner */
    #status-alert {{
      display: none;
      position: fixed;
      top: 14px;
      left: 50%;
      transform: translateX(-50%);
      background: #2b231b;
      border: 1px solid var(--accent-amber);
      color: #f7e2b8;
      padding: 10px 18px;
      border-radius: var(--radius-md);
      font-size: 13px;
      z-index: 1000;
      box-shadow: var(--shadow-md);
      align-items: center;
      gap: 12px;
      max-width: 90vw;
      animation: modalSlideUp 0.35s ease;
    }}
    #status-alert button {{
      background: var(--accent-amber);
      color: #1a150b;
      border: none;
      padding: 4px 10px;
      border-radius: var(--radius-sm);
      font-weight: 600;
      cursor: pointer;
    }}

    /* Main Container */
    #app-container {{
      position: relative;
      z-index: 1;
      width: 100%;
      max-width: 1140px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 14px;
    }}

    /* Screen Views */
    .screen-view {{
      width: 100%;
      display: none;
    }}
    .screen-view.active {{
      display: flex;
    }}

    /* ========================================================
       1. OPENING WELCOME SCREEN WITH GIANT ANIMATED KING
       ======================================================== */
    #opening-screen {{
      min-height: 90vh;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      padding: 20px;
      perspective: 1200px;
    }}

    .welcome-card {{
      background: rgba(33, 30, 27, 0.84);
      border: 1px solid rgba(200, 159, 104, 0.28);
      backdrop-filter: blur(18px);
      padding: 36px 38px 42px;
      border-radius: var(--radius-lg);
      max-width: 600px;
      width: 100%;
      box-shadow: var(--shadow-lg), inset 0 1px 0 rgba(244, 239, 232, 0.08);
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 18px;
      animation: cardEntrance 0.8s cubic-bezier(0.16, 1, 0.3, 1) both;
      transition: transform 0.25s ease-out;
    }}

    /* Giant Animated King Stage in the Center */
    .king-stage {{
      position: relative;
      width: 210px;
      height: 210px;
      display: flex;
      align-items: center;
      justify-content: center;
      margin: -4px 0 2px;
      cursor: pointer;
    }}

    .king-aura {{
      position: absolute;
      width: 170px;
      height: 170px;
      border-radius: 50%;
      background: radial-gradient(circle, rgba(200, 159, 104, 0.32) 0%, rgba(181, 136, 99, 0.08) 55%, transparent 72%);
      animation: auraPulse 3.6s ease-in-out infinite alternate;
      pointer-events: none;
    }}

    .king-orbit-svg {{
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      pointer-events: none;
    }}
    .orbit-ring-outer {{
      transform-origin: 105px 105px;
      animation: spinClockwise 26s linear infinite;
    }}
    .orbit-ring-inner {{
      transform-origin: 105px 105px;
      animation: spinCounter 18s linear infinite;
    }}
    .orbit-diamond {{
      transform-origin: 105px 105px;
      animation: spinClockwise 14s linear infinite;
    }}

    .giant-king-svg {{
      position: relative;
      z-index: 2;
      width: 162px;
      height: 162px;
      overflow: visible;
      filter: drop-shadow(0 12px 22px rgba(0, 0, 0, 0.55));
      transition: transform 0.35s cubic-bezier(0.34, 1.56, 0.64, 1);
    }}
    .king-stage:hover .giant-king-svg {{
      transform: scale(1.06);
    }}

    /* Individual Animated Parts of the Giant King */
    .king-floor-shadow {{
      transform-origin: 22.5px 41px;
      animation: shadowBreathe 4.2s ease-in-out infinite;
    }}
    .king-body-float {{
      transform-origin: 22.5px 25px;
      animation: kingFloat 4.2s ease-in-out infinite;
    }}
    .king-cross-group {{
      transform-origin: 22.5px 9px;
      animation: crossHover 2.8s ease-in-out infinite;
    }}
    .king-mitre-group {{
      transform-origin: 22.5px 18px;
      animation: mitreBreath 3.5s ease-in-out infinite;
    }}
    .king-crown-left {{
      transform-origin: 16px 24px;
      animation: lobeLeftBreath 4.2s ease-in-out infinite;
    }}
    .king-crown-right {{
      transform-origin: 29px 24px;
      animation: lobeRightBreath 4.2s ease-in-out infinite;
    }}
    .king-pedestal-bands {{
      animation: bandShimmer 3.2s ease-in-out infinite alternate;
    }}
    .king-sheen-bar {{
      animation: kingSheenSweep 4.5s ease-in-out infinite;
    }}

    /* Staggered Entrance for Welcome Elements */
    .stagger-1 {{ animation: fadeUpItem 0.65s 0.12s cubic-bezier(0.16, 1, 0.3, 1) both; }}
    .stagger-2 {{ animation: fadeUpItem 0.65s 0.22s cubic-bezier(0.16, 1, 0.3, 1) both; }}
    .stagger-3 {{ animation: fadeUpItem 0.65s 0.32s cubic-bezier(0.16, 1, 0.3, 1) both; }}
    .stagger-4 {{ animation: fadeUpItem 0.65s 0.42s cubic-bezier(0.16, 1, 0.3, 1) both; }}
    .stagger-5 {{ animation: fadeUpItem 0.65s 0.52s cubic-bezier(0.16, 1, 0.3, 1) both; }}

    .badge-tag {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      font-size: 11px;
      font-weight: 600;
      letter-spacing: 1.8px;
      text-transform: uppercase;
      color: var(--text-accent);
      background: rgba(200, 159, 104, 0.14);
      padding: 6px 15px;
      border-radius: 20px;
      border: 1px solid rgba(200, 159, 104, 0.32);
    }}
    .badge-tag .pulse-dot {{
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background: var(--accent-gold);
      animation: dotPulse 1.8s ease-in-out infinite;
    }}

    .welcome-title {{
      font-family: var(--font-serif);
      font-size: 34px;
      font-weight: 800;
      letter-spacing: 1px;
      background: linear-gradient(135deg, #f8f2e8 0%, #dfc08d 55%, #f4efe8 100%);
      background-size: 200% auto;
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      animation: textShimmer 6s linear infinite;
      line-height: 1.25;
    }}

    .welcome-quote {{
      font-size: 19px;
      line-height: 1.55;
      color: #ede6dc;
      font-weight: 400;
      background: rgba(240, 217, 181, 0.045);
      border-left: 4px solid var(--accent-gold);
      padding: 15px 20px;
      border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
      text-align: left;
      width: 100%;
      box-shadow: inset 0 0 20px rgba(200, 159, 104, 0.04);
    }}

    .welcome-desc {{
      font-size: 13.5px;
      color: var(--text-muted);
      line-height: 1.6;
    }}

    .btn-start {{
      position: relative;
      overflow: hidden;
      background: linear-gradient(135deg, #c89f68 0%, #b18650 100%);
      color: #191511;
      border: 1px solid rgba(244, 239, 232, 0.25);
      font-family: var(--font-body);
      font-size: 15px;
      font-weight: 700;
      letter-spacing: 1.2px;
      padding: 16px 48px;
      border-radius: var(--radius-md);
      cursor: pointer;
      box-shadow: 0 6px 24px rgba(200, 159, 104, 0.35);
      transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.25s ease, filter 0.25s ease;
      display: inline-flex;
      align-items: center;
      gap: 10px;
    }}
    .btn-start::after {{
      content: '';
      position: absolute;
      top: -50%;
      left: -75%;
      width: 45%;
      height: 200%;
      background: linear-gradient(90deg, transparent, rgba(255, 250, 240, 0.45), transparent);
      transform: rotate(25deg);
      animation: btnSheen 3.8s ease-in-out infinite;
    }}
    .btn-start:hover {{
      transform: translateY(-3px) scale(1.02);
      box-shadow: 0 10px 30px rgba(200, 159, 104, 0.5);
      filter: brightness(1.06);
    }}
    .btn-start:active {{
      transform: translateY(0) scale(0.98);
    }}
    .btn-start .arrow-icon {{
      display: inline-block;
      transition: transform 0.25s ease;
    }}
    .btn-start:hover .arrow-icon {{
      transform: translateX(4px);
    }}

    /* ========================================================
       2. MODAL & SETUP SCREEN (SIDE & TIME CONTROLS)
       ======================================================== */
    .modal-overlay {{
      display: none;
      position: fixed;
      top: 0; left: 0; right: 0; bottom: 0;
      background: rgba(12, 10, 8, 0.78);
      backdrop-filter: blur(10px);
      z-index: 900;
      align-items: center;
      justify-content: center;
      padding: 16px;
    }}
    .modal-overlay.active {{
      display: flex;
      animation: fadeOverlay 0.25s ease both;
    }}

    .modal-card {{
      background: var(--bg-panel);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-lg);
      width: 100%;
      max-width: 580px;
      box-shadow: var(--shadow-lg);
      padding: 28px;
      display: flex;
      flex-direction: column;
      gap: 20px;
      animation: modalSpring 0.4s cubic-bezier(0.34, 1.56, 0.64, 1) both;
    }}

    .modal-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid var(--border-subtle);
      padding-bottom: 14px;
    }}
    .modal-header h2 {{
      font-family: var(--font-serif);
      font-size: 20px;
      font-weight: 700;
      color: var(--text-main);
    }}

    .setup-section {{
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}
    .setup-label {{
      font-size: 12px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.9px;
      color: var(--text-muted);
    }}

    .color-options {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 12px;
    }}
    .color-btn {{
      background: var(--bg-subtle);
      border: 2px solid transparent;
      border-radius: var(--radius-md);
      padding: 14px 10px;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 8px;
      cursor: pointer;
      color: var(--text-main);
      font-size: 13px;
      font-weight: 500;
      transition: all 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
    }}
    .color-btn:hover {{
      background: var(--bg-panel-hover);
      border-color: var(--border-subtle);
      transform: translateY(-2px);
    }}
    .color-btn.active {{
      border-color: var(--accent-gold);
      background: rgba(200, 159, 104, 0.16);
      color: #ffffff;
      box-shadow: 0 4px 16px rgba(200, 159, 104, 0.2);
    }}
    .color-btn svg {{
      width: 38px;
      height: 38px;
      transition: transform 0.3s ease;
    }}
    .color-btn:hover svg, .color-btn.active svg {{
      transform: scale(1.1) translateY(-2px);
    }}

    /* Time Control category tabs */
    .tc-tabs {{
      display: flex;
      gap: 6px;
      background: var(--bg-subtle);
      padding: 4px;
      border-radius: var(--radius-md);
      overflow-x: auto;
    }}
    .tc-tab {{
      flex: 1;
      background: transparent;
      border: none;
      color: var(--text-muted);
      padding: 8px 12px;
      border-radius: var(--radius-sm);
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.2s ease;
      white-space: nowrap;
      text-align: center;
    }}
    .tc-tab:hover {{
      color: var(--text-main);
    }}
    .tc-tab.active {{
      background: var(--bg-panel);
      color: var(--text-accent);
      box-shadow: var(--shadow-sm);
    }}

    /* Time Control presets grid */
    .tc-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(95px, 1fr));
      gap: 8px;
    }}
    .tc-btn {{
      background: var(--bg-subtle);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-sm);
      padding: 10px 8px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      color: var(--text-main);
      transition: all 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
      animation: fadeUpItem 0.25s ease both;
    }}
    .tc-btn:hover {{
      background: var(--bg-panel-hover);
      border-color: var(--accent-gold);
      transform: translateY(-2px);
    }}
    .tc-btn.active {{
      background: rgba(200, 159, 104, 0.22);
      border-color: var(--accent-gold);
      color: #ffffff;
      font-weight: 700;
      box-shadow: 0 2px 12px rgba(200, 159, 104, 0.2);
    }}
    .tc-btn .tc-name {{
      font-size: 14px;
      font-weight: 600;
    }}
    .tc-btn .tc-desc {{
      font-size: 11px;
      color: var(--text-muted);
    }}

    /* Custom TC inputs */
    #custom-tc-panel {{
      display: none;
      flex-direction: column;
      gap: 12px;
      background: var(--bg-subtle);
      padding: 14px;
      border-radius: var(--radius-md);
      animation: fadeUpItem 0.25s ease both;
    }}
    .custom-row {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      font-size: 13px;
    }}
    .custom-row input[type="number"] {{
      background: var(--bg-panel);
      border: 1px solid var(--border-subtle);
      color: var(--text-main);
      padding: 6px 10px;
      border-radius: var(--radius-sm);
      width: 90px;
      font-size: 14px;
      text-align: center;
      transition: border-color 0.2s ease;
    }}
    .custom-row input[type="number"]:focus {{
      outline: none;
      border-color: var(--accent-gold);
    }}
    .custom-checkbox {{
      display: flex;
      align-items: center;
      gap: 8px;
      cursor: pointer;
    }}

    .modal-actions {{
      display: flex;
      gap: 12px;
      margin-top: 8px;
    }}
    .btn-play {{
      position: relative;
      overflow: hidden;
      flex: 1;
      background: linear-gradient(135deg, #c89f68 0%, #b18650 100%);
      color: #191511;
      border: none;
      padding: 14px;
      border-radius: var(--radius-md);
      font-weight: 700;
      font-size: 15px;
      letter-spacing: 0.5px;
      cursor: pointer;
      transition: all 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
      box-shadow: 0 4px 16px rgba(200, 159, 104, 0.3);
    }}
    .btn-play:hover {{
      transform: translateY(-2px);
      box-shadow: 0 8px 22px rgba(200, 159, 104, 0.45);
      filter: brightness(1.06);
    }}
    .btn-play:active {{
      transform: translateY(0);
    }}

    /* ========================================================
       3. MAIN CHESS GAME SCREEN
       ======================================================== */
    #game-screen {{
      flex-direction: column;
      align-items: center;
      gap: 14px;
      width: 100%;
    }}
    #game-screen.active .board-column {{
      animation: fadeUpItem 0.55s cubic-bezier(0.16, 1, 0.3, 1) both;
    }}
    #game-screen.active .sidebar-column {{
      animation: fadeUpItem 0.55s 0.1s cubic-bezier(0.16, 1, 0.3, 1) both;
    }}

    .game-layout {{
      display: flex;
      flex-direction: row;
      align-items: flex-start;
      justify-content: center;
      gap: 20px;
      width: 100%;
    }}

    .board-column {{
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 8px;
      width: 100%;
      max-width: 580px;
    }}

    .player-bar {{
      width: 100%;
      background: var(--bg-panel);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      padding: 10px 16px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      box-shadow: var(--shadow-sm);
      transition: border-color 0.3s ease, box-shadow 0.3s ease;
    }}
    .player-bar.turn-active {{
      border-color: rgba(200, 159, 104, 0.65);
      box-shadow: 0 4px 18px rgba(200, 159, 104, 0.14);
    }}

    .player-info {{
      display: flex;
      align-items: center;
      gap: 12px;
    }}
    .player-avatar {{
      width: 38px;
      height: 38px;
      border-radius: 50%;
      background: var(--bg-subtle);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 18px;
      border: 2px solid var(--border-subtle);
      transition: transform 0.3s ease, border-color 0.3s ease;
    }}
    .player-bar.turn-active .player-avatar {{
      border-color: var(--accent-gold);
      transform: scale(1.06);
    }}
    .player-details {{
      display: flex;
      flex-direction: column;
    }}
    .player-name {{
      font-weight: 600;
      font-size: 15px;
      color: var(--text-main);
      display: flex;
      align-items: center;
      gap: 8px;
    }}
    .player-sub {{
      font-size: 12px;
      color: var(--text-muted);
    }}

    /* Clock Display */
    .clock-badge {{
      background: #141210;
      border: 2px solid var(--border-subtle);
      border-radius: var(--radius-sm);
      padding: 6px 14px;
      font-family: 'Courier New', Courier, monospace;
      font-size: 22px;
      font-weight: 700;
      color: var(--text-main);
      letter-spacing: 1px;
      min-width: 104px;
      text-align: center;
      transition: all 0.25s ease;
    }}
    .clock-badge.active {{
      border-color: var(--accent-gold);
      color: #fff6e6;
      background: rgba(200, 159, 104, 0.16);
      box-shadow: 0 0 14px rgba(200, 159, 104, 0.35);
    }}
    .clock-badge.low-time {{
      border-color: var(--accent-red);
      color: var(--accent-red);
      background: rgba(223, 98, 92, 0.16);
      animation: pulseAlert 0.8s infinite alternate;
    }}

    /* Chessboard Container */
    .board-wrapper {{
      position: relative;
      width: 100%;
      aspect-ratio: 1 / 1;
      max-width: 580px;
      max-height: 580px;
      background: #2f2822;
      padding: 6px;
      border: 1px solid rgba(200, 159, 104, 0.28);
      border-radius: var(--radius-md);
      box-shadow: var(--shadow-lg);
      user-select: none;
      transition: transform 0.5s cubic-bezier(0.22, 1, 0.36, 1);
    }}
    .board-wrapper.flipping {{
      animation: boardFlipPulse 0.42s cubic-bezier(0.22, 1, 0.36, 1);
    }}

    .chessboard {{
      width: 100%;
      height: 100%;
      display: grid;
      grid-template-columns: repeat(8, 1fr);
      grid-template-rows: repeat(8, 1fr);
      border-radius: 6px;
      overflow: hidden;
    }}

    .square {{
      position: relative;
      width: 100%;
      height: 100%;
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      transition: background-color 0.2s ease;
    }}
    .square.light {{
      background-color: var(--sq-light);
    }}
    .square.dark {{
      background-color: var(--sq-dark);
    }}

    /* Square Coordinates */
    .coord {{
      position: absolute;
      font-size: 10px;
      font-weight: 700;
      pointer-events: none;
      z-index: 2;
      opacity: 0.88;
    }}
    .coord-rank {{
      top: 3px;
      left: 4px;
    }}
    .coord-file {{
      bottom: 2px;
      right: 4px;
    }}
    .square.light .coord {{
      color: var(--sq-dark);
    }}
    .square.dark .coord {{
      color: var(--sq-light);
    }}

    /* Highlights */
    .square.last-move {{
      box-shadow: inset 0 0 0 100px var(--sq-highlight);
    }}
    .square.selected {{
      box-shadow: inset 0 0 0 100px var(--sq-selected);
    }}
    .square.in-check {{
      box-shadow: inset 0 0 0 100px var(--sq-check);
      animation: pulseCheck 1s infinite alternate;
    }}

    /* Legal Move Dots & Rings */
    .legal-dot {{
      width: 28%;
      height: 28%;
      border-radius: 50%;
      background: var(--sq-legal-dot);
      pointer-events: none;
      z-index: 5;
      animation: dotPop 0.22s cubic-bezier(0.34, 1.56, 0.64, 1) both;
    }}
    .legal-capture {{
      position: absolute;
      width: 86%;
      height: 86%;
      border: 4px solid var(--sq-capture-ring);
      border-radius: 50%;
      pointer-events: none;
      z-index: 5;
      animation: dotPop 0.22s cubic-bezier(0.34, 1.56, 0.64, 1) both;
    }}

    /* Capture ripple effect */
    .capture-ripple {{
      position: absolute;
      width: 40%;
      height: 40%;
      border-radius: 50%;
      border: 3px solid rgba(240, 217, 181, 0.85);
      pointer-events: none;
      z-index: 6;
      animation: rippleBurst 0.42s ease-out forwards;
    }}

    /* Pieces */
    .piece {{
      position: relative;
      width: 100%;
      height: 100%;
      display: flex;
      align-items: center;
      justify-content: center;
      z-index: 4;
      cursor: grab;
      transition: transform 0.16s cubic-bezier(0.34, 1.56, 0.64, 1);
      will-change: transform;
    }}
    .piece:hover {{
      transform: translateY(-2px) scale(1.04);
    }}
    .square.selected .piece {{
      transform: translateY(-3px) scale(1.07);
    }}
    .piece:active {{
      cursor: grabbing;
      transform: scale(1.09);
    }}
    .piece svg {{
      width: 88%;
      height: 88%;
      filter: drop-shadow(0 3px 5px rgba(0, 0, 0, 0.34));
      pointer-events: none;
    }}

    /* Status Bar below board */
    .status-bar {{
      width: 100%;
      background: var(--bg-panel);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-sm);
      padding: 10px 14px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 13px;
      box-shadow: var(--shadow-sm);
    }}
    .status-message {{
      display: flex;
      align-items: center;
      gap: 8px;
      font-weight: 500;
    }}
    .thinking-spinner {{
      display: none;
      width: 14px;
      height: 14px;
      border: 2px solid rgba(244, 239, 232, 0.2);
      border-top-color: var(--accent-gold);
      border-radius: 50%;
      animation: spin 0.6s linear infinite;
    }}
    .thinking-spinner.active {{
      display: inline-block;
    }}

    /* Bottom action controls */
    .game-actions {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      width: 100%;
    }}
    .btn-action {{
      flex: 1;
      min-width: 80px;
      background: var(--bg-subtle);
      border: 1px solid var(--border-subtle);
      color: var(--text-main);
      padding: 9px 12px;
      border-radius: var(--radius-sm);
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      transition: all 0.22s cubic-bezier(0.34, 1.56, 0.64, 1);
    }}
    .btn-action .act-icon {{
      display: inline-block;
      transition: transform 0.3s ease;
    }}
    .btn-action:hover {{
      background: var(--bg-panel-hover);
      border-color: var(--accent-gold);
      transform: translateY(-2px);
    }}
    .btn-action:hover .icon-spin {{
      transform: rotate(180deg);
    }}
    .btn-action:hover .icon-flip {{
      transform: rotateY(180deg);
    }}
    .btn-action:hover .icon-undo {{
      transform: translateX(-3px);
    }}
    .btn-action:active {{
      transform: translateY(0) scale(0.97);
    }}
    .btn-action.btn-danger:hover {{
      background: rgba(223, 98, 92, 0.18);
      border-color: var(--accent-red);
      color: var(--accent-red);
    }}

    /* Right column: Move History & Match Details */
    .sidebar-column {{
      width: 320px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }}

    .sidebar-card {{
      background: var(--bg-panel);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      box-shadow: var(--shadow-sm);
    }}
    .sidebar-title {{
      font-size: 13px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.9px;
      color: var(--text-muted);
      border-bottom: 1px solid var(--border-subtle);
      padding-bottom: 8px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}

    .move-list-box {{
      height: 390px;
      overflow-y: auto;
      background: #171513;
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-sm);
      padding: 8px;
      font-size: 13px;
      display: flex;
      flex-direction: column;
      gap: 2px;
      scroll-behavior: smooth;
    }}
    .move-row {{
      display: flex;
      padding: 4px 6px;
      border-radius: 4px;
      animation: moveRowSlide 0.2s ease both;
    }}
    .move-row:nth-child(even) {{
      background: rgba(255, 255, 255, 0.02);
    }}
    .move-num {{
      width: 44px;
      color: var(--text-muted);
      font-weight: 600;
    }}
    .move-san {{
      flex: 1;
      padding: 2px 6px;
      border-radius: 3px;
      font-weight: 500;
      transition: background-color 0.2s ease;
    }}
    .move-san.active {{
      background: rgba(200, 159, 104, 0.28);
      color: #fff6e6;
      font-weight: 700;
    }}

    /* FEN / PGN tools */
    .sidebar-footer {{
      display: flex;
      gap: 8px;
    }}
    .btn-small {{
      background: var(--bg-subtle);
      border: 1px solid var(--border-subtle);
      color: var(--text-muted);
      font-size: 11px;
      padding: 6px 10px;
      border-radius: var(--radius-sm);
      cursor: pointer;
      transition: all 0.2s ease;
    }}
    .btn-small:hover {{
      color: var(--text-main);
      border-color: var(--accent-gold);
    }}

    /* ========================================================
       4. PROMOTION MODAL
       ======================================================== */
    #promo-modal .modal-card {{
      max-width: 340px;
      align-items: center;
      text-align: center;
    }}
    .promo-choices {{
      display: flex;
      gap: 12px;
      margin-top: 10px;
    }}
    .promo-btn {{
      background: var(--bg-subtle);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      padding: 10px;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      transition: all 0.22s cubic-bezier(0.34, 1.56, 0.64, 1);
    }}
    .promo-btn:hover {{
      background: var(--bg-panel-hover);
      border-color: var(--accent-gold);
      transform: scale(1.12) translateY(-3px);
    }}
    .promo-btn svg {{
      width: 48px;
      height: 48px;
    }}

    /* ========================================================
       5. GAME COMPLETION RESULT MODAL
       ======================================================== */
    #result-modal .modal-card {{
      max-width: 480px;
      text-align: center;
      align-items: center;
      padding: 36px 28px;
    }}
    .result-badge {{
      font-size: 52px;
      margin-bottom: 4px;
      animation: badgeBounce 0.7s cubic-bezier(0.34, 1.56, 0.64, 1) both;
    }}
    .result-title {{
      font-family: var(--font-serif);
      font-size: 22px;
      font-weight: 700;
      color: var(--text-main);
      line-height: 1.4;
    }}
    .result-reason {{
      font-size: 14px;
      color: var(--text-muted);
    }}
    .result-details {{
      background: var(--bg-subtle);
      border-radius: var(--radius-md);
      padding: 14px 20px;
      width: 100%;
      font-size: 13px;
      display: flex;
      justify-content: space-around;
      margin: 10px 0;
    }}
    .result-stat {{
      display: flex;
      flex-direction: column;
      gap: 4px;
    }}
    .result-stat-val {{
      font-weight: 700;
      color: var(--text-accent);
    }}

    /* ========================================================
       KEYFRAME ANIMATIONS
       ======================================================== */
    @keyframes bgGridDrift {{
      0% {{ transform: perspective(900px) rotateX(48deg) translateY(0); }}
      100% {{ transform: perspective(900px) rotateX(48deg) translateY(96px); }}
    }}
    @keyframes orbFloat {{
      0% {{ transform: translate(0, 0) scale(1); }}
      100% {{ transform: translate(40px, -30px) scale(1.12); }}
    }}
    @keyframes moteRise {{
      0% {{ transform: translateY(100vh) scale(0.6); opacity: 0; }}
      15% {{ opacity: 0.7; }}
      85% {{ opacity: 0.6; }}
      100% {{ transform: translateY(-10vh) scale(1.1); opacity: 0; }}
    }}
    @keyframes cardEntrance {{
      from {{ opacity: 0; transform: translateY(24px) scale(0.95); }}
      to {{ opacity: 1; transform: translateY(0) scale(1); }}
    }}
    @keyframes fadeUpItem {{
      from {{ opacity: 0; transform: translateY(14px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes fadeOverlay {{
      from {{ opacity: 0; }}
      to {{ opacity: 1; }}
    }}
    @keyframes modalSpring {{
      from {{ opacity: 0; transform: translateY(24px) scale(0.94); }}
      to {{ opacity: 1; transform: translateY(0) scale(1); }}
    }}
    @keyframes auraPulse {{
      from {{ transform: scale(0.92); opacity: 0.65; }}
      to {{ transform: scale(1.12); opacity: 1; }}
    }}
    @keyframes spinClockwise {{
      from {{ transform: rotate(0deg); }}
      to {{ transform: rotate(360deg); }}
    }}
    @keyframes spinCounter {{
      from {{ transform: rotate(360deg); }}
      to {{ transform: rotate(0deg); }}
    }}
    @keyframes kingFloat {{
      0%, 100% {{ transform: translateY(1.5px); }}
      50% {{ transform: translateY(-4.5px); }}
    }}
    @keyframes shadowBreathe {{
      0%, 100% {{ transform: scaleX(1.06); opacity: 0.55; }}
      50% {{ transform: scaleX(0.84); opacity: 0.3; }}
    }}
    @keyframes crossHover {{
      0%, 100% {{ transform: translateY(0) scale(1); filter: drop-shadow(0 0 1px rgba(223, 192, 141, 0.4)); }}
      50% {{ transform: translateY(-1.6px) scale(1.08); filter: drop-shadow(0 0 4px rgba(223, 192, 141, 0.95)); }}
    }}
    @keyframes mitreBreath {{
      0%, 100% {{ transform: scaleY(1); }}
      50% {{ transform: scaleY(1.04) translateY(-0.5px); }}
    }}
    @keyframes lobeLeftBreath {{
      0%, 100% {{ transform: rotate(0deg); }}
      50% {{ transform: rotate(-1.5deg) translateY(-0.6px); }}
    }}
    @keyframes lobeRightBreath {{
      0%, 100% {{ transform: rotate(0deg); }}
      50% {{ transform: rotate(1.5deg) translateY(-0.6px); }}
    }}
    @keyframes bandShimmer {{
      from {{ stroke: #26201b; }}
      to {{ stroke: #c89f68; }}
    }}
    @keyframes kingSheenSweep {{
      0% {{ transform: translateX(-60px) skewX(-22deg); opacity: 0; }}
      20% {{ opacity: 0.55; }}
      55% {{ transform: translateX(70px) skewX(-22deg); opacity: 0; }}
      100% {{ transform: translateX(70px) skewX(-22deg); opacity: 0; }}
    }}
    @keyframes dotPulse {{
      0%, 100% {{ transform: scale(1); opacity: 0.7; }}
      50% {{ transform: scale(1.5); opacity: 1; }}
    }}
    @keyframes textShimmer {{
      0% {{ background-position: 0% center; }}
      100% {{ background-position: 200% center; }}
    }}
    @keyframes btnSheen {{
      0%, 60% {{ left: -75%; }}
      100% {{ left: 145%; }}
    }}
    @keyframes spin {{
      to {{ transform: rotate(360deg); }}
    }}
    @keyframes pulseAlert {{
      from {{ transform: scale(1); }}
      to {{ transform: scale(1.03); }}
    }}
    @keyframes pulseCheck {{
      from {{ box-shadow: inset 0 0 0 100px rgba(206, 72, 68, 0.65); }}
      to {{ box-shadow: inset 0 0 0 100px rgba(206, 72, 68, 0.92); }}
    }}
    @keyframes dotPop {{
      from {{ transform: scale(0.3); opacity: 0; }}
      to {{ transform: scale(1); opacity: 1; }}
    }}
    @keyframes rippleBurst {{
      from {{ transform: scale(0.5); opacity: 0.9; }}
      to {{ transform: scale(2.1); opacity: 0; }}
    }}
    @keyframes boardFlipPulse {{
      0% {{ transform: scale(1) rotateY(0deg); }}
      50% {{ transform: scale(0.96) rotateY(90deg); }}
      100% {{ transform: scale(1) rotateY(0deg); }}
    }}
    @keyframes moveRowSlide {{
      from {{ opacity: 0; transform: translateX(-8px); }}
      to {{ opacity: 1; transform: translateX(0); }}
    }}
    @keyframes badgeBounce {{
      0% {{ transform: scale(0.2) rotate(-15deg); opacity: 0; }}
      65% {{ transform: scale(1.18) rotate(4deg); opacity: 1; }}
      100% {{ transform: scale(1) rotate(0deg); }}
    }}

    /* Responsive */
    @media (max-width: 900px) {{
      .game-layout {{
        flex-direction: column;
        align-items: center;
      }}
      .sidebar-column {{
        width: 100%;
        max-width: 580px;
      }}
      .move-list-box {{
        height: 150px;
      }}
    }}
    @media (max-width: 500px) {{
      .welcome-card {{
        padding: 28px 18px 32px;
      }}
      .king-stage {{
        width: 170px;
        height: 170px;
      }}
      .giant-king-svg {{
        width: 132px;
        height: 132px;
      }}
      .welcome-title {{
        font-size: 24px;
      }}
      .welcome-quote {{
        font-size: 16px;
      }}
      .clock-badge {{
        font-size: 18px;
        padding: 4px 10px;
        min-width: 80px;
      }}
    }}
  </style>
</head>
<body>

  <!-- Animated Atmospheric Background -->
  <div class="ambient-bg" aria-hidden="true">
    <div class="ambient-grid"></div>
    <div class="ambient-orb orb-1"></div>
    <div class="ambient-orb orb-2"></div>
    <div class="ambient-orb orb-3"></div>
    <div class="motes-layer" id="motes-layer"></div>
  </div>

  <!-- Toast Notification -->
  <div id="toast-msg"></div>

  <!-- Diagnostic Alert Banner -->
  <div id="status-alert">
    <span id="status-alert-text">Status Alert</span>
    <button onclick="document.getElementById('status-alert').style.display='none'">Dismiss</button>
  </div>

  <div id="app-container">

    <!-- ========================================================
         SCREEN 1: WELCOME SCREEN (GIANT FULLY-ANIMATED KING)
         ======================================================== -->
    <div id="opening-screen" class="screen-view active">
      <div class="welcome-card" id="welcome-card">

        <!-- Giant Animated King Centerpiece -->
        <div class="king-stage" id="king-stage" title="Jeevan Kundu — Supreme King">
          <div class="king-aura"></div>

          <!-- Orbital Celestial Rings -->
          <svg class="king-orbit-svg" viewBox="0 0 210 210" aria-hidden="true">
            <circle class="orbit-ring-outer" cx="105" cy="105" r="94" fill="none" stroke="rgba(200, 159, 104, 0.36)" stroke-width="1.2" stroke-dasharray="10 8 2 8"/>
            <circle class="orbit-ring-inner" cx="105" cy="105" r="78" fill="none" stroke="rgba(240, 217, 181, 0.25)" stroke-width="1" stroke-dasharray="3 9"/>
            <g class="orbit-diamond">
              <polygon points="105,6 109,11 105,16 101,11" fill="#dfc08d" opacity="0.85"/>
              <polygon points="105,194 109,199 105,204 101,199" fill="#dfc08d" opacity="0.55"/>
            </g>
          </svg>

          <!-- Giant Multi-Part Animated King SVG -->
          <svg class="giant-king-svg" viewBox="0 0 45 45" xmlns="http://www.w3.org/2000/svg">
            <defs>
              <linearGradient id="kingIvoryGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="#fffdf8"/>
                <stop offset="55%" stop-color="#f3e5cc"/>
                <stop offset="100%" stop-color="#d4b07b"/>
              </linearGradient>
              <linearGradient id="kingCrownGrad" x1="0%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" stop-color="#f6deb4"/>
                <stop offset="100%" stop-color="#c89f68"/>
              </linearGradient>
              <clipPath id="kingBodyClip">
                <path d="M11.5 37c5.5 3.5 15.5 3.5 21 0v-7s9-4.5 6-10.5c-4-6.5-13.5-3.5-16 4V27v-3.5c-3.5-7.5-13-10.5-16-4-3 6 5 10 5 10z"/>
              </clipPath>
            </defs>

            <!-- Dynamic Floor Shadow -->
            <ellipse class="king-floor-shadow" cx="22.5" cy="41.5" rx="13" ry="2.2" fill="rgba(0,0,0,0.55)"/>

            <!-- Whole King Floating Body -->
            <g class="king-body-float" fill="none" fill-rule="evenodd" stroke="#26201b" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.35">

              <!-- Animated Apex Crown Cross -->
              <g class="king-cross-group">
                <path stroke="#dfc08d" stroke-width="2" stroke-linejoin="miter" d="M22.5 11.4V5.6M19.7 7.8h5.6"/>
                <path stroke="#26201b" stroke-width="0.9" stroke-linejoin="miter" d="M22.5 11.4V5.6M19.7 7.8h5.6"/>
              </g>

              <!-- Animated Central Crown Mitre -->
              <g class="king-mitre-group">
                <path fill="url(#kingCrownGrad)" stroke-linecap="butt" stroke-linejoin="miter" d="M22.5 25s4.5-7.5 3-10.5c0 0-1-2.5-3-2.5s-3 2.5-3 2.5c-1.5 3 3 10.5 3 10.5"/>
              </g>

              <!-- Animated Left & Right Crown Arches -->
              <g class="king-crown-left">
                <path fill="url(#kingIvoryGrad)" d="M22.5 27v-3.5c-3.5-7.5-13-10.5-16-4-3 6 5 10 5 10v7c2.7 1.7 6.8 2.6 11 2.6V27z"/>
              </g>
              <g class="king-crown-right">
                <path fill="url(#kingIvoryGrad)" d="M22.5 27v-3.5c2.5-7.5 12-10.5 16-4 3 6-6 10.5-6 10.5v7c-2.7 1.7-6.2 2.6-10 2.6V27z"/>
              </g>

              <!-- Animated Sheen Reflection Across King Silhouette -->
              <g clip-path="url(#kingBodyClip)">
                <rect class="king-sheen-bar" x="-15" y="10" width="12" height="35" fill="rgba(255, 255, 255, 0.42)"/>
              </g>

              <!-- Pedestal Bands with Gentle Shimmer -->
              <g class="king-pedestal-bands">
                <path d="M11.5 30c5.5-3 15.5-3 21 0m-21 3.5c5.5-3 15.5-3 21 0m-21 3.5c5.5-3 15.5-3 21 0"/>
              </g>
            </g>
          </svg>
        </div>

        <div class="badge-tag stagger-1">
          <span class="pulse-dot"></span> The Ultimate Chess Bot
        </div>
        <h1 class="welcome-title stagger-2">Jeevan Kundu</h1>
        <div class="welcome-quote stagger-3">
          "You think you can defeat Jeevan 🤣, Good luck."
        </div>
        <p class="welcome-desc stagger-4">
          Powered by the genuine Stockfish 19 WebAssembly neural engine. Instant 0.1s Grandmaster precision &amp; official FIDE rules.
        </p>
        <button id="btn-open-setup" class="btn-start stagger-5">
          <span>START GAME</span> <span class="arrow-icon">→</span>
        </button>
      </div>
    </div>

    <!-- ========================================================
         SCREEN 2: GAME SCREEN
         ======================================================== -->
    <div id="game-screen" class="screen-view">
      <div class="game-layout">

        <!-- Left: Chessboard Column -->
        <div class="board-column">

          <!-- Jeevan Kundu (Opponent) Top Bar -->
          <div class="player-bar" id="opponent-bar">
            <div class="player-info">
              <div class="player-avatar">♔</div>
              <div class="player-details">
                <div class="player-name">
                  Jeevan Kundu
                  <span id="opponent-color-badge" style="font-size: 11px; color: var(--text-muted);">(Black)</span>
                </div>
                <div class="player-sub">Grandmaster AI • Stockfish 19</div>
              </div>
            </div>
            <div class="clock-badge" id="opponent-clock">10:00</div>
          </div>

          <!-- Board Area -->
          <div class="board-wrapper" id="board-wrapper">
            <div class="chessboard" id="board"></div>
          </div>

          <!-- User Bottom Bar -->
          <div class="player-bar" id="user-bar">
            <div class="player-info">
              <div class="player-avatar">👤</div>
              <div class="player-details">
                <div class="player-name">
                  You
                  <span id="user-color-badge" style="font-size: 11px; color: var(--text-muted);">(White)</span>
                </div>
                <div class="player-sub" id="user-rating-sub">Challenger</div>
              </div>
            </div>
            <div class="clock-badge" id="user-clock">10:00</div>
          </div>

          <!-- Status Bar -->
          <div class="status-bar">
            <div class="status-message">
              <span class="thinking-spinner" id="thinking-spinner"></span>
              <span id="game-status-text">Your turn</span>
            </div>
            <div id="engine-status-badge" style="font-size: 11px; color: var(--text-muted);">Stockfish 19 Loading...</div>
          </div>

          <!-- Action Buttons -->
          <div class="game-actions">
            <button class="btn-action" id="btn-new-game" title="Configure and start new match">
              <span class="act-icon icon-spin">⚙</span> New Game
            </button>
            <button class="btn-action" id="btn-restart" title="Restart with current settings">
              <span class="act-icon icon-spin">↻</span> Restart
            </button>
            <button class="btn-action" id="btn-undo" title="Take back move">
              <span class="act-icon icon-undo">↶</span> Undo
            </button>
            <button class="btn-action btn-danger" id="btn-resign" title="Resign game to Jeevan Kundu">
              <span class="act-icon">⚐</span> Resign
            </button>
          </div>

        </div>

        <!-- Right: Sidebar with Moves & Match info -->
        <div class="sidebar-column">
          <div class="sidebar-card">
            <div class="sidebar-title">
              <span>Move History</span>
              <span id="sidebar-tc-badge" style="font-size: 11px; color: var(--text-accent);">10+0 Rapid</span>
            </div>
            <div class="move-list-box" id="move-list-box"></div>
            <div class="sidebar-footer">
              <button class="btn-small" id="btn-copy-pgn" title="Copy PGN notation">Copy PGN</button>
              <button class="btn-small" id="btn-copy-fen" title="Copy FEN string">Copy FEN</button>
            </div>
          </div>
        </div>

      </div>
    </div>

  </div>

  <!-- ========================================================
       MODAL: GAME SETUP (SIDE & TIME CONTROL)
       ======================================================== -->
  <div class="modal-overlay" id="setup-modal">
    <div class="modal-card">
      <div class="modal-header">
        <h2>Game Settings</h2>
        <span style="font-size: 13px; color: var(--text-muted);">Match Setup</span>
      </div>

      <!-- Side Selection -->
      <div class="setup-section">
        <div class="setup-label">Choose Your Side</div>
        <div class="color-options">
          <button class="color-btn active" data-side="w" id="side-white">
            <svg viewBox="0 0 45 45">{styled_pieces['wK']}</svg>
            <span>Play as White</span>
          </button>
          <button class="color-btn" data-side="b" id="side-black">
            <svg viewBox="0 0 45 45">{styled_pieces['bK']}</svg>
            <span>Play as Black</span>
          </button>
          <button class="color-btn" data-side="random" id="side-random">
            <div style="font-size: 26px; line-height: 38px;">🎲</div>
            <span>Random Side</span>
          </button>
        </div>
        <div id="side-assignment-preview" style="font-size: 12px; color: var(--text-accent); text-align: center; margin-top: 4px;">
          You: White ♔ | Jeevan Kundu: Black ♚
        </div>
      </div>

      <!-- Time Control Selection -->
      <div class="setup-section">
        <div class="setup-label">Choose Time Control</div>
        <div class="tc-tabs">
          <button class="tc-tab" data-cat="bullet">Bullet</button>
          <button class="tc-tab" data-cat="blitz">Blitz</button>
          <button class="tc-tab active" data-cat="rapid">Rapid</button>
          <button class="tc-tab" data-cat="classical">Classical</button>
          <button class="tc-tab" data-cat="custom">Custom</button>
        </div>

        <!-- Presets Grid -->
        <div class="tc-grid" id="tc-presets-container"></div>

        <!-- Custom Panel -->
        <div id="custom-tc-panel">
          <div class="custom-row">
            <span>Starting Time (minutes):</span>
            <input type="number" id="custom-mins" min="1" max="180" value="10">
          </div>
          <div class="custom-row">
            <span>Increment per move (seconds):</span>
            <input type="number" id="custom-inc" min="0" max="60" value="0">
          </div>
          <label class="custom-checkbox">
            <input type="checkbox" id="custom-unlimited">
            <span>Unlimited time (No time limit)</span>
          </label>
        </div>

        <div id="tc-selected-display" style="font-size: 12px; color: var(--text-muted); text-align: center; margin-top: 4px;">
          Selected: Rapid 10+0 (10 minutes)
        </div>
      </div>

      <div class="modal-actions">
        <button class="btn-play" id="btn-start-match">START MATCH</button>
      </div>
    </div>
  </div>

  <!-- ========================================================
       MODAL: PAWN PROMOTION
       ======================================================== -->
  <div class="modal-overlay" id="promo-modal">
    <div class="modal-card">
      <h3 style="font-family: var(--font-serif); font-size: 18px;">Pawn Promotion</h3>
      <p style="font-size: 13px; color: var(--text-muted);">Select the promotion piece:</p>
      <div class="promo-choices" id="promo-choices"></div>
    </div>
  </div>

  <!-- ========================================================
       MODAL: RESULT SCREEN
       ======================================================== -->
  <div class="modal-overlay" id="result-modal">
    <div class="modal-card">
      <div class="result-badge" id="result-badge">🏆</div>
      <div class="result-title" id="result-title">Congratulations! You defeated Jeevan Kundu!</div>
      <div class="result-reason" id="result-reason">by Checkmate</div>

      <div class="result-details">
        <div class="result-stat">
          <span style="color: var(--text-muted);">Result</span>
          <span class="result-stat-val" id="res-score">1 - 0</span>
        </div>
        <div class="result-stat">
          <span style="color: var(--text-muted);">Total Moves</span>
          <span class="result-stat-val" id="res-moves">42</span>
        </div>
        <div class="result-stat">
          <span style="color: var(--text-muted);">Time Control</span>
          <span class="result-stat-val" id="res-tc">10+0</span>
        </div>
      </div>

      <div class="modal-actions" style="width: 100%;">
        <button class="btn-play" id="btn-play-again">PLAY AGAIN</button>
        <button class="btn-action" onclick="document.getElementById('result-modal').classList.remove('active')">Review Board</button>
      </div>
    </div>
  </div>

  <!-- ========================================================
       SCRIPTS: PIECES, CHESS.JS & APPLICATION LOGIC
       ======================================================== -->
  <script>
    // Embedded SVG Piece Templates
    const PIECE_SVGS = {json.dumps(styled_pieces)};

    // Embedded Official Chess.js v1.4.0
    const Chess = (function() {{
      const exports = {{}};
      {chess_code}
      return exports.Chess;
    }})();
  </script>

  <script>
    /**
     * Atmospheric Particles & Interactive Welcome Parallax
     */
    (function initAtmosphere() {{
      const layer = document.getElementById('motes-layer');
      if (layer) {{
        for (let i = 0; i < 20; i++) {{
          const m = document.createElement('div');
          m.className = 'mote';
          m.style.left = Math.random() * 100 + '%';
          m.style.animationDuration = (10 + Math.random() * 14) + 's';
          m.style.animationDelay = (-Math.random() * 18) + 's';
          const size = (2.5 + Math.random() * 3.5).toFixed(1) + 'px';
          m.style.width = size;
          m.style.height = size;
          layer.appendChild(m);
        }}
      }}

      const opening = document.getElementById('opening-screen');
      const card = document.getElementById('welcome-card');
      if (opening && card) {{
        opening.addEventListener('mousemove', (e) => {{
          if (!opening.classList.contains('active')) return;
          const rect = opening.getBoundingClientRect();
          const nx = (e.clientX - rect.left) / rect.width - 0.5;
          const ny = (e.clientY - rect.top) / rect.height - 0.5;
          card.style.transform = `rotateY(${{(nx * 6).toFixed(2)}}deg) rotateX(${{(-ny * 6).toFixed(2)}}deg)`;
        }});
        opening.addEventListener('mouseleave', () => {{
          card.style.transform = 'rotateY(0deg) rotateX(0deg)';
        }});
      }}
    }})();

    function showToast(message) {{
      const t = document.getElementById('toast-msg');
      if (!t) return;
      t.textContent = message;
      t.classList.add('visible');
      clearTimeout(showToast._timer);
      showToast._timer = setTimeout(() => t.classList.remove('visible'), 2200);
    }}

    /**
     * Web Audio Sound Synthesizer (100% offline, zero-file dependency)
     */
    class ChessAudio {{
      constructor() {{
        this.ctx = null;
      }}
      init() {{
        if (!this.ctx) {{
          const AudioContext = window.AudioContext || window.webkitAudioContext;
          if (AudioContext) this.ctx = new AudioContext();
        }}
      }}
      playTone(freq, dur, type = 'sine', gainVal = 0.15) {{
        try {{
          this.init();
          if (!this.ctx) return;
          const osc = this.ctx.createOscillator();
          const gain = this.ctx.createGain();
          osc.type = type;
          osc.frequency.setValueAtTime(freq, this.ctx.currentTime);
          gain.gain.setValueAtTime(gainVal, this.ctx.currentTime);
          gain.gain.exponentialRampToValueAtTime(0.0001, this.ctx.currentTime + dur);
          osc.connect(gain);
          gain.connect(this.ctx.destination);
          osc.start();
          osc.stop(this.ctx.currentTime + dur);
        }} catch(e) {{}}
      }}
      move() {{
        this.playTone(320, 0.06, 'triangle', 0.18);
      }}
      capture() {{
        this.playTone(180, 0.08, 'square', 0.22);
      }}
      check() {{
        this.playTone(580, 0.12, 'sine', 0.25);
        setTimeout(() => this.playTone(720, 0.14, 'sine', 0.25), 60);
      }}
      gameOver() {{
        this.playTone(440, 0.2, 'sine', 0.2);
        setTimeout(() => this.playTone(554, 0.2, 'sine', 0.2), 120);
        setTimeout(() => this.playTone(659, 0.35, 'sine', 0.25), 240);
      }}
    }}
    const sound = new ChessAudio();

    /**
     * Precision Chess Clock Engine
     */
    class PrecisionClock {{
      constructor() {{
        this.whiteTimeMs = 600000;
        this.blackTimeMs = 600000;
        this.incrementMs = 0;
        this.isUnlimited = false;
        this.activeColor = null;
        this.lastTimestamp = null;
        this.intervalId = null;
        this.onTick = null;
        this.onTimeout = null;
      }}

      configure(initialMins, incrementSecs, isUnlimited = false) {{
        this.stop();
        this.isUnlimited = isUnlimited;
        this.whiteTimeMs = initialMins * 60 * 1000;
        this.blackTimeMs = initialMins * 60 * 1000;
        this.incrementMs = incrementSecs * 1000;
        this.activeColor = null;
        this.lastTimestamp = null;
      }}

      start(color) {{
        this.activeColor = color;
        this.lastTimestamp = performance.now();
        if (this.intervalId) clearInterval(this.intervalId);
        this.intervalId = setInterval(() => this.tick(), 50);
        if (this.onTick) this.onTick();
      }}

      stop() {{
        if (this.intervalId) {{
          clearInterval(this.intervalId);
          this.intervalId = null;
        }}
        this.activeColor = null;
        this.lastTimestamp = null;
      }}

      tick() {{
        if (!this.activeColor || this.isUnlimited) return;
        const now = performance.now();
        const delta = now - this.lastTimestamp;
        this.lastTimestamp = now;

        if (this.activeColor === 'w') {{
          this.whiteTimeMs = Math.max(0, this.whiteTimeMs - delta);
          if (this.whiteTimeMs <= 0) {{
            this.stop();
            if (this.onTimeout) this.onTimeout('w');
            return;
          }}
        }} else {{
          this.blackTimeMs = Math.max(0, this.blackTimeMs - delta);
          if (this.blackTimeMs <= 0) {{
            this.stop();
            if (this.onTimeout) this.onTimeout('b');
            return;
          }}
        }}

        if (this.onTick) this.onTick();
      }}

      switchTurn() {{
        if (this.isUnlimited) return;
        if (this.activeColor && this.lastTimestamp) {{
          const now = performance.now();
          const delta = now - this.lastTimestamp;
          if (this.activeColor === 'w') {{
            this.whiteTimeMs = Math.max(0, this.whiteTimeMs - delta);
          }} else {{
            this.blackTimeMs = Math.max(0, this.blackTimeMs - delta);
          }}
          this.lastTimestamp = now;
        }}

        if (this.activeColor === 'w') {{
          this.whiteTimeMs += this.incrementMs;
          this.activeColor = 'b';
        }} else if (this.activeColor === 'b') {{
          this.blackTimeMs += this.incrementMs;
          this.activeColor = 'w';
        }}

        this.lastTimestamp = performance.now();
        if (this.onTick) this.onTick();
      }}

      format(ms) {{
        if (this.isUnlimited) return "∞";
        const totalSecs = Math.max(0, ms / 1000);
        const mins = Math.floor(totalSecs / 60);
        const secs = Math.floor(totalSecs % 60);
        if (totalSecs < 10) {{
          const tenths = Math.floor((ms % 1000) / 100);
          return `${{String(secs).padStart(2, '0')}}.${{tenths}}`;
        }}
        return `${{String(mins).padStart(2, '0')}}:${{String(secs).padStart(2, '0')}}`;
      }}
    }}

    /**
     * Stockfish 19 Engine Controller (Ultra-fast <= 0.1s response, full Skill Level 20 accuracy)
     */
    class Stockfish19Controller {{
      constructor() {{
        this.worker = null;
        this.hasUciOk = false;
        this.isReady = false;
        this.isThinking = false;
        this.currentRequestId = 0;
        this.activeRequestId = 0;
        this.onBestMove = null;
        this.onStatusChange = null;
        this.watchdogTimer = null;
        this.engineFlavor = 'stockfish-19-lite-single.js';
        this.readyCallbacks = [];
      }}

      init() {{
        return new Promise((resolve) => {{
          try {{
            if (this.worker) {{
              try {{ this.worker.terminate(); }} catch(e) {{}}
            }}

            this.hasUciOk = false;
            this.isReady = false;
            this.worker = new Worker(this.engineFlavor);

            this.worker.onerror = (err) => {{
              console.warn("Stockfish 19 worker notice:", err);
              if (this.engineFlavor !== 'stockfish-19-asm.js') {{
                console.log("Switching to stockfish-19-asm.js...");
                this.engineFlavor = 'stockfish-19-asm.js';
                this.init().then(resolve);
                return;
              }}
              this.showProtocolWarning();
            }};

            this.worker.onmessage = (e) => {{
              const raw = typeof e.data === 'string' ? e.data : '';
              const lines = raw.split(/\\r?\\n/);
              for (const line of lines) {{
                const msg = line.trim();
                if (!msg) continue;

                if (msg === 'uciok') {{
                  this.hasUciOk = true;
                  // Max strength, 32MB transposition hash, 0 overhead for instant <=0.1s response
                  this.worker.postMessage('setoption name Skill Level value 20');
                  this.worker.postMessage('setoption name Hash value 32');
                  this.worker.postMessage('setoption name Move Overhead value 0');
                  this.worker.postMessage('isready');
                }} else if (msg === 'readyok') {{
                  this.isReady = true;
                  const label = this.engineFlavor.includes('asm') ? 'Stockfish 19 JS Ready' : 'Stockfish 19 WASM Ready';
                  if (this.onStatusChange) this.onStatusChange(label);
                  while (this.readyCallbacks.length > 0) {{
                    const cb = this.readyCallbacks.shift();
                    try {{ cb(); }} catch(err) {{ console.error(err); }}
                  }}
                  resolve(true);
                }} else if (msg.startsWith('bestmove')) {{
                  this.handleBestMove(msg);
                }}
              }}
            }};

            this.worker.postMessage('uci');

            // Generous 15s timeout so 1.8MB WASM compiles cleanly without prematurely falling back to slow asm.js
            setTimeout(() => {{
              if (!this.isReady) {{
                if (this.engineFlavor !== 'stockfish-19-asm.js') {{
                  this.engineFlavor = 'stockfish-19-asm.js';
                  this.init().then(resolve);
                }} else {{
                  this.showProtocolWarning();
                  resolve(false);
                }}
              }}
            }}, 15000);

          }} catch(e) {{
            console.error("Worker creation failed:", e);
            this.showProtocolWarning();
            resolve(false);
          }}
        }});
      }}

      whenReady(cb) {{
        if (this.isReady) {{
          cb();
        }} else {{
          this.readyCallbacks.push(cb);
        }}
      }}

      showProtocolWarning() {{
        const alertBox = document.getElementById('status-alert');
        const alertText = document.getElementById('status-alert-text');
        if (alertBox && alertText) {{
          alertBox.style.display = 'flex';
          alertText.innerHTML = `<strong>Browser Security Notice:</strong> For genuine Stockfish 19 WebAssembly to load without local origin restrictions, run <code>start.bat</code> or <code>python server.py</code> at <strong>http://localhost:8080</strong>.`;
        }}
      }}

      newGame() {{
        this.currentRequestId++;
        this.isThinking = false;
        if (this.watchdogTimer) clearTimeout(this.watchdogTimer);
        if (this.worker && this.hasUciOk) {{
          this.isReady = false;
          this.worker.postMessage('stop');
          this.worker.postMessage('ucinewgame');
          this.worker.postMessage('isready');
        }}
      }}

      searchMove(uciMoves, fen, options = {{}}) {{
        const reqId = ++this.currentRequestId;
        this.isThinking = true;

        this.whenReady(() => {{
          // Ignore if a newer request or stop() superseded this while waiting for readyok
          if (!this.worker || reqId !== this.currentRequestId || !this.isThinking) return;

          this.activeRequestId = reqId;
          if (this.watchdogTimer) clearTimeout(this.watchdogTimer);

          // Full UCI move history preserves repetition detection and search heuristics
          if (Array.isArray(uciMoves) && uciMoves.length > 0) {{
            this.worker.postMessage('position startpos moves ' + uciMoves.join(' '));
          }} else if (Array.isArray(uciMoves) && uciMoves.length === 0) {{
            this.worker.postMessage('position startpos');
          }} else {{
            this.worker.postMessage('position fen ' + fen);
          }}

          // Target <= 0.1s (80ms movetime gives ~50k nodes & depth 11-14 in Stockfish 19 WASM!)
          let thinkMs = 80;
          if (!options.isUnlimited && options.aiRemainingMs !== undefined) {{
            thinkMs = Math.min(80, Math.max(25, Math.floor(options.aiRemainingMs * 0.05)));
          }}

          this.worker.postMessage(`go movetime ${{thinkMs}}`);

          // Hard watchdog at 600ms so the bot can never freeze
          this.watchdogTimer = setTimeout(() => {{
            if (this.isThinking && this.activeRequestId === reqId) {{
              this.worker.postMessage('stop');
            }}
          }}, 600);
        }});
      }}

      stop() {{
        this.currentRequestId++;
        this.isThinking = false;
        if (this.watchdogTimer) clearTimeout(this.watchdogTimer);
        if (this.worker) this.worker.postMessage('stop');
      }}

      handleBestMove(msg) {{
        if (!this.isThinking || this.activeRequestId !== this.currentRequestId) return;
        this.isThinking = false;
        if (this.watchdogTimer) clearTimeout(this.watchdogTimer);

        const parts = msg.split(' ');
        const moveStr = parts[1];
        if (!moveStr || moveStr === '(none)') return;

        const from = moveStr.slice(0, 2);
        const to = moveStr.slice(2, 4);
        const promotion = moveStr.length > 4 ? moveStr[4].toLowerCase() : undefined;

        if (this.onBestMove) {{
          this.onBestMove({{ from, to, promotion, uci: moveStr }});
        }}
      }}
    }}

    /**
     * Standard Time Control Presets
     */
    const TIME_CONTROLS = {{
      bullet: [
        {{ label: '1+0', mins: 1, inc: 0, desc: '1 min' }},
        {{ label: '1+1', mins: 1, inc: 1, desc: '1m + 1s' }},
        {{ label: '2+1', mins: 2, inc: 1, desc: '2m + 1s' }}
      ],
      blitz: [
        {{ label: '3+0', mins: 3, inc: 0, desc: '3 min' }},
        {{ label: '3+2', mins: 3, inc: 2, desc: '3m + 2s' }},
        {{ label: '5+0', mins: 5, inc: 0, desc: '5 min' }},
        {{ label: '5+3', mins: 5, inc: 3, desc: '5m + 3s' }}
      ],
      rapid: [
        {{ label: '10+0', mins: 10, inc: 0, desc: '10 min' }},
        {{ label: '10+5', mins: 10, inc: 5, desc: '10m + 5s' }},
        {{ label: '15+10', mins: 15, inc: 10, desc: '15m + 10s' }},
        {{ label: '25+0', mins: 25, inc: 0, desc: '25 min' }}
      ],
      classical: [
        {{ label: '30+0', mins: 30, inc: 0, desc: '30 min' }},
        {{ label: '30+20', mins: 30, inc: 20, desc: '30m + 20s' }},
        {{ label: '60+0', mins: 60, inc: 0, desc: '60 min' }},
        {{ label: '90+30', mins: 90, inc: 30, desc: '90m + 30s' }},
        {{ label: '120+0', mins: 120, inc: 0, desc: '120 min' }}
      ]
    }};

    /**
     * Main Chess Application Manager
     */
    class ChessGameManager {{
      constructor() {{
        this.chess = new Chess();
        this.clock = new PrecisionClock();
        this.engine = new Stockfish19Controller();

        this.userColor = 'w';
        this.boardOrientation = 'w';
        this.selectedSquare = null;
        this.legalMovesForSelected = [];
        this.lastMove = null;
        this.pendingMoveAnimation = null;
        this.pendingPromotion = null;
        this.isGameOver = false;

        this.draggedFromSquare = null;

        this.selectedSideOption = 'w';
        this.currentTcCategory = 'rapid';
        this.selectedTc = {{ label: '10+0', mins: 10, inc: 0, isUnlimited: false, desc: '10 min' }};

        this.initDOM();
        this.initEngine();
      }}

      initDOM() {{
        document.getElementById('btn-open-setup').addEventListener('click', () => {{
          sound.init();
          this.openSetupModal();
        }});
        document.getElementById('king-stage').addEventListener('click', () => {{
          sound.init();
          this.openSetupModal();
        }});

        document.querySelectorAll('.color-btn').forEach(btn => {{
          btn.addEventListener('click', () => {{
            document.querySelectorAll('.color-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            this.selectedSideOption = btn.dataset.side;
            this.updateSidePreview();
          }});
        }});

        document.querySelectorAll('.tc-tab').forEach(tab => {{
          tab.addEventListener('click', () => {{
            document.querySelectorAll('.tc-tab').forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            this.currentTcCategory = tab.dataset.cat;
            this.renderTcPresets();
          }});
        }});

        document.getElementById('custom-mins').addEventListener('input', () => this.updateCustomTc());
        document.getElementById('custom-inc').addEventListener('input', () => this.updateCustomTc());
        document.getElementById('custom-unlimited').addEventListener('change', () => this.updateCustomTc());

        document.getElementById('btn-start-match').addEventListener('click', () => {{
          this.startNewMatch();
        }});

        document.getElementById('btn-new-game').addEventListener('click', () => this.openSetupModal());
        document.getElementById('btn-restart').addEventListener('click', () => this.restartGame());
        document.getElementById('btn-undo').addEventListener('click', () => this.undoMove());
        document.getElementById('btn-resign').addEventListener('click', () => this.resignGame());

        document.getElementById('btn-play-again').addEventListener('click', () => {{
          document.getElementById('result-modal').classList.remove('active');
          this.openSetupModal();
        }});

        document.getElementById('btn-copy-pgn').addEventListener('click', () => {{
          navigator.clipboard.writeText(this.chess.pgn());
          showToast("PGN copied to clipboard!");
        }});
        document.getElementById('btn-copy-fen').addEventListener('click', () => {{
          navigator.clipboard.writeText(this.chess.fen());
          showToast("FEN copied to clipboard!");
        }});

        this.clock.onTick = () => this.renderClocks();
        this.clock.onTimeout = (loser) => this.handleTimeout(loser);

        this.renderTcPresets();
      }}

      initEngine() {{
        this.engine.onBestMove = (move) => this.handleEngineMove(move);
        this.engine.onStatusChange = (status) => {{
          document.getElementById('engine-status-badge').textContent = status;
        }};
        this.engine.init();
      }}

      openSetupModal() {{
        document.getElementById('setup-modal').classList.add('active');
      }}

      updateSidePreview() {{
        const preview = document.getElementById('side-assignment-preview');
        if (this.selectedSideOption === 'w') {{
          preview.textContent = "You: White ♔ | Jeevan Kundu: Black ♚";
        }} else if (this.selectedSideOption === 'b') {{
          preview.textContent = "You: Black ♚ | Jeevan Kundu: White ♔";
        }} else {{
          preview.textContent = "Random: Side assigned automatically at game start!";
        }}
      }}

      renderTcPresets() {{
        const container = document.getElementById('tc-presets-container');
        const customPanel = document.getElementById('custom-tc-panel');

        if (this.currentTcCategory === 'custom') {{
          container.style.display = 'none';
          customPanel.style.display = 'flex';
          this.updateCustomTc();
          return;
        }}

        container.style.display = 'grid';
        customPanel.style.display = 'none';
        container.innerHTML = '';

        const presets = TIME_CONTROLS[this.currentTcCategory] || [];
        presets.forEach((tc, idx) => {{
          const btn = document.createElement('button');
          btn.className = 'tc-btn';
          btn.style.animationDelay = (idx * 35) + 'ms';
          if (this.selectedTc.label === tc.label && !this.selectedTc.isCustom) {{
            btn.classList.add('active');
          }}
          btn.innerHTML = `<span class="tc-name">${{tc.label}}</span><span class="tc-desc">${{tc.desc}}</span>`;
          btn.addEventListener('click', () => {{
            document.querySelectorAll('.tc-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            this.selectedTc = {{ ...tc, isCustom: false, isUnlimited: false }};
            document.getElementById('tc-selected-display').textContent = `Selected: ${{this.currentTcCategory.toUpperCase()}} ${{tc.label}} (${{tc.desc}})`;
          }});
          container.appendChild(btn);
        }});
      }}

      updateCustomTc() {{
        const mins = Math.max(1, parseInt(document.getElementById('custom-mins').value) || 10);
        const inc = Math.max(0, parseInt(document.getElementById('custom-inc').value) || 0);
        const isUnlimited = document.getElementById('custom-unlimited').checked;

        this.selectedTc = {{
          label: isUnlimited ? 'Unlimited' : `${{mins}}+${{inc}}`,
          mins: mins,
          inc: inc,
          isUnlimited: isUnlimited,
          isCustom: true,
          desc: isUnlimited ? 'No time limit' : `${{mins}}m + ${{inc}}s`
        }};

        document.getElementById('tc-selected-display').textContent = isUnlimited
          ? 'Selected: Unlimited time (No time limit)'
          : `Selected: Custom ${{mins}} min + ${{inc}}s increment`;
      }}

      startNewMatch() {{
        document.getElementById('setup-modal').classList.remove('active');
        document.getElementById('opening-screen').classList.remove('active');
        document.getElementById('game-screen').classList.add('active');

        if (this.selectedSideOption === 'random') {{
          this.userColor = Math.random() < 0.5 ? 'w' : 'b';
        }} else {{
          this.userColor = this.selectedSideOption;
        }}
        this.boardOrientation = this.userColor;

        this.clock.configure(this.selectedTc.mins, this.selectedTc.inc, this.selectedTc.isUnlimited);

        document.getElementById('sidebar-tc-badge').textContent = this.selectedTc.label;
        if (this.userColor === 'w') {{
          document.getElementById('user-color-badge').textContent = '(White)';
          document.getElementById('opponent-color-badge').textContent = '(Black)';
        }} else {{
          document.getElementById('user-color-badge').textContent = '(Black)';
          document.getElementById('opponent-color-badge').textContent = '(White)';
        }}

        this.resetGameState();
      }}

      restartGame() {{
        if (confirm("Restart current game with Jeevan Kundu?")) {{
          this.clock.configure(this.selectedTc.mins, this.selectedTc.inc, this.selectedTc.isUnlimited);
          this.resetGameState();
        }}
      }}

      resetGameState() {{
        this.engine.stop();
        this.engine.newGame();
        this.chess.reset();
        this.isGameOver = false;
        this.selectedSquare = null;
        this.legalMovesForSelected = [];
        this.lastMove = null;
        this.pendingMoveAnimation = null;

        this.renderBoard();
        this.renderMoveHistory();
        this.renderClocks();
        this.updateGameStatus();

        this.clock.start('w');

        if (this.userColor === 'b') {{
          this.triggerEngineTurn();
        }}
      }}

      undoMove() {{
        if (this.isGameOver || this.engine.isThinking) return;

        const currentMovesCount = this.chess.history().length;
        if (currentMovesCount < 2) {{
          if (currentMovesCount === 1 && this.userColor === 'b') {{
            this.chess.undo();
            this.resetGameState();
            return;
          }}
          return;
        }}

        this.chess.undo();
        this.chess.undo();

        this.selectedSquare = null;
        this.legalMovesForSelected = [];
        this.pendingMoveAnimation = null;
        const hist = this.chess.history({{ verbose: true }});
        this.lastMove = hist.length > 0 ? hist[hist.length - 1] : null;

        this.renderBoard();
        this.renderMoveHistory();
        this.updateGameStatus();

        this.clock.activeColor = this.userColor;
        this.clock.lastTimestamp = performance.now();
        this.renderClocks();
      }}

      resignGame() {{
        if (this.isGameOver) return;
        if (confirm("Are you sure you want to resign to Jeevan Kundu?")) {{
          this.endGame('resignation', this.userColor === 'w' ? 'b' : 'w');
        }}
      }}

      handleTimeout(loserColor) {{
        if (this.isGameOver) return;
        const winner = loserColor === 'w' ? 'b' : 'w';
        this.endGame('timeout', winner);
      }}

      triggerEngineTurn() {{
        this.updateGameStatus();
        document.getElementById('thinking-spinner').classList.add('active');

        const whiteTime = this.clock.whiteTimeMs;
        const blackTime = this.clock.blackTimeMs;
        const inc = this.clock.incrementMs;

        const uciMoves = this.chess.history({{ verbose: true }}).map(
          m => m.from + m.to + (m.promotion || '')
        );

        this.engine.searchMove(uciMoves, this.chess.fen(), {{
          isUnlimited: this.selectedTc.isUnlimited,
          wtime: whiteTime,
          btime: blackTime,
          winc: inc,
          binc: inc,
          aiRemainingMs: this.userColor === 'w' ? blackTime : whiteTime
        }});
      }}

      handleEngineMove(moveData) {{
        if (this.isGameOver) return;

        document.getElementById('thinking-spinner').classList.remove('active');

        const moveRes = this.chess.move({{
          from: moveData.from,
          to: moveData.to,
          promotion: moveData.promotion || 'q'
        }});

        if (!moveRes) {{
          console.error("Illegal move returned by Stockfish:", moveData);
          return;
        }}

        this.lastMove = moveRes;
        this.pendingMoveAnimation = moveRes;
        this.clock.switchTurn();

        if (moveRes.captured) sound.capture();
        else sound.move();

        if (this.chess.inCheck()) sound.check();

        this.renderBoard();
        this.renderMoveHistory();

        if (this.checkGameCompletion()) return;

        this.updateGameStatus();
      }}

      handleSquareClick(square) {{
        if (this.isGameOver || this.engine.isThinking) return;
        if (this.chess.turn() !== this.userColor) return;

        const piece = this.chess.get(square);

        if (piece && piece.color === this.userColor) {{
          if (this.selectedSquare === square) {{
            this.selectedSquare = null;
            this.legalMovesForSelected = [];
          }} else {{
            this.selectedSquare = square;
            this.legalMovesForSelected = this.chess.moves({{ square, verbose: true }});
          }}
          this.renderBoard();
          return;
        }}

        if (this.selectedSquare) {{
          const isLegal = this.legalMovesForSelected.some(m => m.to === square);
          if (isLegal) {{
            const movingPiece = this.chess.get(this.selectedSquare);
            const isPawn = movingPiece && movingPiece.type === 'p';
            const isPromotionRank = (this.userColor === 'w' && square[1] === '8') || (this.userColor === 'b' && square[1] === '1');

            if (isPawn && isPromotionRank) {{
              this.showPromotionModal(this.selectedSquare, square);
              return;
            }}

            this.executePlayerMove(this.selectedSquare, square);
          }} else {{
            this.selectedSquare = null;
            this.legalMovesForSelected = [];
            this.renderBoard();
          }}
        }}
      }}

      showPromotionModal(from, to) {{
        this.pendingPromotion = {{ from, to }};
        const modal = document.getElementById('promo-modal');
        const container = document.getElementById('promo-choices');
        container.innerHTML = '';

        const promoPieces = ['q', 'r', 'b', 'n'];
        promoPieces.forEach(p => {{
          const btn = document.createElement('button');
          btn.className = 'promo-btn';
          const pieceKey = (this.userColor === 'w' ? 'w' : 'b') + p.toUpperCase();
          btn.innerHTML = `<svg viewBox="0 0 45 45">${{PIECE_SVGS[pieceKey]}}</svg>`;
          btn.addEventListener('click', () => {{
            modal.classList.remove('active');
            this.executePlayerMove(from, to, p);
          }});
          container.appendChild(btn);
        }});

        modal.classList.add('active');
      }}

      executePlayerMove(from, to, promotion = 'q', isDragDrop = false) {{
        const moveRes = this.chess.move({{ from, to, promotion }});
        if (!moveRes) return;

        this.selectedSquare = null;
        this.legalMovesForSelected = [];
        this.lastMove = moveRes;
        this.pendingMoveAnimation = isDragDrop ? null : moveRes;

        this.clock.switchTurn();

        if (moveRes.captured) sound.capture();
        else sound.move();

        if (this.chess.inCheck()) sound.check();

        this.renderBoard();
        this.renderMoveHistory();

        if (this.checkGameCompletion()) return;

        this.triggerEngineTurn();
      }}

      checkGameCompletion() {{
        if (this.chess.isCheckmate()) {{
          const winner = this.chess.turn() === 'w' ? 'b' : 'w';
          this.endGame('checkmate', winner);
          return true;
        }}
        if (this.chess.isStalemate()) {{
          this.endGame('stalemate', null);
          return true;
        }}
        if (this.chess.isThreefoldRepetition()) {{
          this.endGame('threefold', null);
          return true;
        }}
        if (this.chess.isInsufficientMaterial()) {{
          this.endGame('insufficient', null);
          return true;
        }}
        if (this.chess.isDraw()) {{
          this.endGame('draw', null);
          return true;
        }}
        return false;
      }}

      endGame(reason, winner) {{
        this.isGameOver = true;
        this.clock.stop();
        this.engine.stop();
        document.getElementById('thinking-spinner').classList.remove('active');
        sound.gameOver();

        const modal = document.getElementById('result-modal');
        const badge = document.getElementById('result-badge');
        const title = document.getElementById('result-title');
        const reasonText = document.getElementById('result-reason');
        const resScore = document.getElementById('res-score');
        const resMoves = document.getElementById('res-moves');
        const resTc = document.getElementById('res-tc');

        resMoves.textContent = Math.ceil(this.chess.history().length / 2);
        resTc.textContent = this.selectedTc.label;

        let reasonStr = "";
        if (reason === 'checkmate') reasonStr = "by Checkmate";
        else if (reason === 'timeout') reasonStr = "on Time forfeit";
        else if (reason === 'resignation') reasonStr = "by Resignation";
        else if (reason === 'stalemate') reasonStr = "by Stalemate";
        else if (reason === 'threefold') reasonStr = "by Threefold Repetition";
        else if (reason === 'insufficient') reasonStr = "by Insufficient Material";
        else reasonStr = "by 50-Move Draw Rule";
        reasonText.textContent = reasonStr;

        if (winner === this.userColor) {{
          badge.textContent = "🏆";
          title.textContent = "Congratulations! You defeated Jeevan Kundu!";
          resScore.textContent = this.userColor === 'w' ? "1 - 0" : "0 - 1";
        }} else if (winner !== null) {{
          badge.textContent = "🤣";
          title.textContent = "HAHA! Khelna sikh le 100 elo ke bot 🤣";
          resScore.textContent = this.userColor === 'w' ? "0 - 1" : "1 - 0";
        }} else {{
          badge.textContent = "🤝";
          title.textContent = "Well played! It's a draw.";
          resScore.textContent = "½ - ½";
        }}

        modal.classList.add('active');
        this.updateGameStatus();
      }}

      updateGameStatus() {{
        const statusEl = document.getElementById('game-status-text');
        const userBar = document.getElementById('user-bar');
        const oppBar = document.getElementById('opponent-bar');

        if (this.isGameOver) {{
          statusEl.textContent = "Game Over";
          userBar.classList.remove('turn-active');
          oppBar.classList.remove('turn-active');
          return;
        }}

        const isUserTurn = this.chess.turn() === this.userColor;
        const inCheck = this.chess.inCheck();

        userBar.classList.toggle('turn-active', isUserTurn);
        oppBar.classList.toggle('turn-active', !isUserTurn);

        if (isUserTurn) {{
          statusEl.textContent = inCheck ? "Check! Your turn" : "Your turn";
        }} else {{
          statusEl.textContent = inCheck ? "Check! Jeevan Kundu is thinking..." : "Jeevan Kundu is thinking...";
        }}
      }}

      renderBoard() {{
        const boardEl = document.getElementById('board');
        boardEl.innerHTML = '';

        const ranks = this.boardOrientation === 'w' ? ['8','7','6','5','4','3','2','1'] : ['1','2','3','4','5','6','7','8'];
        const files = this.boardOrientation === 'w' ? ['a','b','c','d','e','f','g','h'] : ['h','g','f','e','d','c','b','a'];

        let checkSquare = null;
        if (this.chess.inCheck()) {{
          const turn = this.chess.turn();
          for (let r = 1; r <= 8; r++) {{
            for (let f of ['a','b','c','d','e','f','g','h']) {{
              const p = this.chess.get(f + r);
              if (p && p.type === 'k' && p.color === turn) {{
                checkSquare = f + r;
                break;
              }}
            }}
          }}
        }}

        // Prepare smooth piece slide animation coordinates if a move just occurred
        const animMove = this.pendingMoveAnimation;
        this.pendingMoveAnimation = null;

        const slidePairs = [];
        if (animMove) {{
          slidePairs.push({{ from: animMove.from, to: animMove.to, captured: !!animMove.captured }});
          // Also slide Rook on castling (O-O or O-O-O)
          if (animMove.flags && (animMove.flags.includes('k') || animMove.flags.includes('q'))) {{
            const rRank = animMove.color === 'w' ? '1' : '8';
            if (animMove.flags.includes('k')) slidePairs.push({{ from: 'h' + rRank, to: 'f' + rRank }});
            if (animMove.flags.includes('q')) slidePairs.push({{ from: 'a' + rRank, to: 'd' + rRank }});
          }}
        }}

        const coordOf = (sq) => ({{
          col: files.indexOf(sq[0]),
          row: ranks.indexOf(sq[1])
        }});

        ranks.forEach((r, rIdx) => {{
          files.forEach((f, fIdx) => {{
            const sqName = f + r;
            // Official FIDE Article 2.1: h1 MUST be light, a1 MUST be dark ("white on right")
            const isLight = ((f.charCodeAt(0) - 97) + parseInt(r, 10)) % 2 === 0;

            const sqDiv = document.createElement('div');
            sqDiv.className = `square ${{isLight ? 'light' : 'dark'}}`;
            sqDiv.dataset.square = sqName;

            if (this.lastMove && (this.lastMove.from === sqName || this.lastMove.to === sqName)) {{
              sqDiv.classList.add('last-move');
            }}

            if (this.selectedSquare === sqName) {{
              sqDiv.classList.add('selected');
            }}

            if (checkSquare === sqName) {{
              sqDiv.classList.add('in-check');
            }}

            if (fIdx === 0) {{
              const rLabel = document.createElement('span');
              rLabel.className = 'coord coord-rank';
              rLabel.textContent = r;
              sqDiv.appendChild(rLabel);
            }}
            if (rIdx === 7) {{
              const fLabel = document.createElement('span');
              fLabel.className = 'coord coord-file';
              fLabel.textContent = f;
              sqDiv.appendChild(fLabel);
            }}

            const piece = this.chess.get(sqName);
            if (piece) {{
              const pieceKey = piece.color + piece.type.toUpperCase();
              const pieceDiv = document.createElement('div');
              pieceDiv.className = 'piece';
              pieceDiv.innerHTML = PIECE_SVGS[pieceKey] || '';

              // Animate sliding from previous square
              const slide = slidePairs.find(s => s.to === sqName);
              if (slide) {{
                const fromPos = coordOf(slide.from);
                const toPos = coordOf(slide.to);
                const dxPct = (fromPos.col - toPos.col) * 100;
                const dyPct = (fromPos.row - toPos.row) * 100;
                if (pieceDiv.animate) {{
                  pieceDiv.animate(
                    [
                      {{ transform: `translate(${{dxPct}}%, ${{dyPct}}%) scale(1.07)` }},
                      {{ transform: 'translate(0%, 0%) scale(1)' }}
                    ],
                    {{ duration: 155, easing: 'cubic-bezier(0.22, 1, 0.36, 1)' }}
                  );
                }}
                if (slide.captured) {{
                  const ripple = document.createElement('div');
                  ripple.className = 'capture-ripple';
                  sqDiv.appendChild(ripple);
                }}
              }}

              // Drag & Drop
              if (piece.color === this.userColor && this.chess.turn() === this.userColor && !this.engine.isThinking && !this.isGameOver) {{
                pieceDiv.setAttribute('draggable', 'true');
                pieceDiv.addEventListener('dragstart', (e) => {{
                  this.draggedFromSquare = sqName;
                  this.selectedSquare = sqName;
                  this.legalMovesForSelected = this.chess.moves({{ square: sqName, verbose: true }});
                  e.dataTransfer.setData('text/plain', sqName);
                  e.dataTransfer.effectAllowed = 'move';
                  // Highlight legal targets without rebuilding the dragged element
                  document.querySelectorAll('.square').forEach(el => {{
                    el.classList.remove('selected');
                    el.querySelectorAll('.legal-dot, .legal-capture').forEach(m => m.remove());
                    if (el.dataset.square === sqName) el.classList.add('selected');
                    const targetMove = this.legalMovesForSelected.find(m => m.to === el.dataset.square);
                    if (targetMove) {{
                      const hasCap = !!this.chess.get(el.dataset.square);
                      const marker = document.createElement('div');
                      marker.className = hasCap ? 'legal-capture' : 'legal-dot';
                      el.appendChild(marker);
                    }}
                  }});
                }});
              }}
              sqDiv.appendChild(pieceDiv);
            }}

            // Drag over / drop
            sqDiv.addEventListener('dragover', (e) => {{
              e.preventDefault();
              e.dataTransfer.dropEffect = 'move';
            }});
            sqDiv.addEventListener('drop', (e) => {{
              e.preventDefault();
              const fromSq = e.dataTransfer.getData('text/plain') || this.draggedFromSquare;
              if (fromSq && fromSq !== sqName) {{
                const isLegal = this.legalMovesForSelected.some(m => m.to === sqName);
                if (isLegal) {{
                  const movingPiece = this.chess.get(fromSq);
                  const isPawn = movingPiece && movingPiece.type === 'p';
                  const isPromotionRank = (this.userColor === 'w' && sqName[1] === '8') || (this.userColor === 'b' && sqName[1] === '1');
                  if (isPawn && isPromotionRank) {{
                    this.showPromotionModal(fromSq, sqName);
                    return;
                  }}
                  this.executePlayerMove(fromSq, sqName, 'q', true);
                }}
              }}
              this.draggedFromSquare = null;
            }});

            if (this.selectedSquare && this.legalMovesForSelected.some(m => m.to === sqName)) {{
              const hasCapture = piece !== null && piece !== undefined;
              const marker = document.createElement('div');
              marker.className = hasCapture ? 'legal-capture' : 'legal-dot';
              sqDiv.appendChild(marker);
            }}

            sqDiv.addEventListener('click', () => this.handleSquareClick(sqName));
            boardEl.appendChild(sqDiv);
          }});
        }});
      }}

      renderMoveHistory() {{
        const box = document.getElementById('move-list-box');
        box.innerHTML = '';

        const history = this.chess.history({{ verbose: true }});
        let moveRow = null;

        for (let i = 0; i < history.length; i++) {{
          const isWhite = i % 2 === 0;
          if (isWhite) {{
            moveRow = document.createElement('div');
            moveRow.className = 'move-row';
            const num = document.createElement('span');
            num.className = 'move-num';
            num.textContent = `${{Math.floor(i / 2) + 1}}.`;
            moveRow.appendChild(num);
            box.appendChild(moveRow);
          }}

          const moveSpan = document.createElement('span');
          moveSpan.className = 'move-san';
          if (i === history.length - 1) moveSpan.classList.add('active');
          moveSpan.textContent = history[i].san;
          moveRow.appendChild(moveSpan);
        }}

        box.scrollTop = box.scrollHeight;
      }}

      renderClocks() {{
        const userClockEl = document.getElementById('user-clock');
        const oppClockEl = document.getElementById('opponent-clock');

        const whiteTime = this.clock.format(this.clock.whiteTimeMs);
        const blackTime = this.clock.format(this.clock.blackTimeMs);

        if (this.userColor === 'w') {{
          userClockEl.textContent = whiteTime;
          oppClockEl.textContent = blackTime;
          userClockEl.classList.toggle('active', this.clock.activeColor === 'w');
          oppClockEl.classList.toggle('active', this.clock.activeColor === 'b');
          userClockEl.classList.toggle('low-time', !this.clock.isUnlimited && this.clock.whiteTimeMs < 10000);
          oppClockEl.classList.toggle('low-time', !this.clock.isUnlimited && this.clock.blackTimeMs < 10000);
        }} else {{
          userClockEl.textContent = blackTime;
          oppClockEl.textContent = whiteTime;
          userClockEl.classList.toggle('active', this.clock.activeColor === 'b');
          oppClockEl.classList.toggle('active', this.clock.activeColor === 'w');
          userClockEl.classList.toggle('low-time', !this.clock.isUnlimited && this.clock.blackTimeMs < 10000);
          oppClockEl.classList.toggle('low-time', !this.clock.isUnlimited && this.clock.whiteTimeMs < 10000);
        }}
      }}
    }}

    window.addEventListener('DOMContentLoaded', () => {{
      window.gameApp = new ChessGameManager();
    }});
  </script>
</body>
</html>
'''

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(html_content)

print(f"Generated index.html ({len(html_content)} bytes)")
