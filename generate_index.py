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

    /* Chess.com-style Captured Pieces & FIDE Material Points Row */
    .captured-row {{
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 6px;
      margin-top: 3px;
      min-height: 20px;
    }}
    .material-pill {{
      font-size: 11px;
      font-weight: 600;
      color: var(--text-accent);
      background: rgba(200, 159, 104, 0.12);
      border: 1px solid rgba(200, 159, 104, 0.25);
      border-radius: 4px;
      padding: 1px 6px;
      white-space: nowrap;
    }}
    .captured-strip {{
      display: inline-flex;
      align-items: center;
      height: 18px;
    }}
    .captured-piece-icon {{
      width: 17px;
      height: 17px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.6));
      animation: dotPop 0.22s ease both;
    }}
    .captured-piece-icon.same-type {{
      margin-left: -7px;
    }}
    .captured-piece-icon.new-type {{
      margin-left: 3px;
    }}
    .captured-piece-icon svg {{
      width: 100%;
      height: 100%;
    }}
    .material-adv {{
      font-size: 11.5px;
      font-weight: 800;
      color: #161412;
      background: var(--accent-gold);
      border-radius: 4px;
      padding: 1px 6px;
      line-height: 1.3;
      animation: dotPop 0.25s ease both;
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

    /* Board Row (Eval Bar + Chessboard) */
    .board-row {{
      width: 100%;
      display: flex;
      align-items: stretch;
      justify-content: center;
      gap: 8px;
    }}

    /* Chess.com-style Vertical Evaluation Bar */
    .eval-bar {{
      display: none;
      width: 26px;
      flex-shrink: 0;
      border-radius: var(--radius-sm);
      overflow: hidden;
      position: relative;
      background: #26201b;
      border: 1px solid var(--border-subtle);
      box-shadow: var(--shadow-sm);
      flex-direction: column;
    }}
    .eval-bar.active {{
      display: flex;
      animation: fadeUpItem 0.35s ease both;
    }}
    .eval-bar-fill {{
      width: 100%;
      background: #f4efe8;
      transition: height 0.45s cubic-bezier(0.22, 1, 0.36, 1);
      position: absolute;
      left: 0;
    }}
    .eval-bar-fill.from-bottom {{
      bottom: 0;
    }}
    .eval-bar-fill.from-top {{
      top: 0;
    }}
    .eval-bar-label {{
      position: absolute;
      left: 0;
      right: 0;
      text-align: center;
      font-size: 9.5px;
      font-weight: 800;
      z-index: 2;
      padding: 3px 1px;
      letter-spacing: -0.3px;
      pointer-events: none;
    }}
    .eval-bar-label.top {{
      top: 2px;
      color: #f4efe8;
    }}
    .eval-bar-label.bottom {{
      bottom: 2px;
      color: #26201b;
    }}
    .eval-bar-label.flipped-top {{
      top: 2px;
      color: #26201b;
    }}
    .eval-bar-label.flipped-bottom {{
      bottom: 2px;
      color: #f4efe8;
    }}

    /* Chessboard Container */
    .board-wrapper {{
      position: relative;
      flex: 1;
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

    .board-arrow-svg {{
      position: absolute;
      inset: 6px;
      width: calc(100% - 12px);
      height: calc(100% - 12px);
      pointer-events: none;
      z-index: 6;
    }}

    /* Square Move Classification Badge (Chess.com style) */
    .move-badge-sq {{
      position: absolute;
      top: -4px;
      right: -4px;
      width: 22px;
      height: 22px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 11px;
      font-weight: 900;
      color: #161412;
      border: 2px solid #161412;
      box-shadow: 0 2px 6px rgba(0, 0, 0, 0.55);
      z-index: 7;
      pointer-events: none;
      animation: dotPop 0.28s cubic-bezier(0.34, 1.56, 0.64, 1) both;
    }}

    /* Recommended Hint Highlight */
    .square.hint-sq {{
      box-shadow: inset 0 0 0 4px #dfc08d, inset 0 0 18px rgba(212, 175, 114, 0.65);
      animation: auraPulse 1.1s ease-in-out infinite alternate;
    }}
    .btn-action.btn-hint {{
      border-color: rgba(200, 159, 104, 0.48);
      color: var(--text-accent);
    }}
    .btn-action.btn-hint:hover:not(:disabled) {{
      background: rgba(200, 159, 104, 0.18);
      border-color: var(--accent-gold);
      color: #fff6e6;
    }}
    .btn-action.btn-hint:disabled {{
      opacity: 0.4;
      cursor: not-allowed;
      transform: none;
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
    .btn-review-trigger {{
      width: 100%;
      background: linear-gradient(135deg, #c89f68 0%, #b18650 100%);
      color: #191511;
      border: none;
      padding: 10px 14px;
      border-radius: var(--radius-sm);
      font-size: 13px;
      font-weight: 700;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 7px;
      transition: all 0.22s cubic-bezier(0.34, 1.56, 0.64, 1);
      box-shadow: 0 3px 12px rgba(200, 159, 104, 0.25);
    }}
    .btn-review-trigger:hover:not(:disabled) {{
      transform: translateY(-2px);
      box-shadow: 0 6px 18px rgba(200, 159, 104, 0.4);
      filter: brightness(1.06);
    }}
    .btn-review-trigger:disabled {{
      opacity: 0.45;
      cursor: not-allowed;
    }}

    /* ========================================================
       GAME REVIEW PANEL (CHESS.COM STYLE, NO GREEN/PURPLE)
       ======================================================== */
    #sidebar-review-panel {{
      display: none;
      flex-direction: column;
      gap: 10px;
      animation: fadeUpItem 0.35s ease both;
    }}
    #sidebar-review-panel.active {{
      display: flex;
    }}

    .review-progress-box {{
      background: #171513;
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-sm);
      padding: 10px 12px;
      display: flex;
      flex-direction: column;
      gap: 7px;
    }}
    .review-progress-label {{
      font-size: 12px;
      color: var(--text-accent);
      display: flex;
      justify-content: space-between;
      font-weight: 600;
    }}
    .review-progress-track {{
      width: 100%;
      height: 6px;
      background: var(--bg-subtle);
      border-radius: 4px;
      overflow: hidden;
    }}
    .review-progress-fill {{
      height: 100%;
      width: 0%;
      background: linear-gradient(90deg, #c89f68, #f0d9b5);
      transition: width 0.2s ease;
    }}

    /* Accuracy & Estimated Elo Cards */
    .accuracy-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
    }}
    .accuracy-card {{
      background: #171513;
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-sm);
      padding: 10px 8px;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 4px;
      text-align: center;
    }}
    .accuracy-who {{
      font-size: 11px;
      color: var(--text-muted);
      font-weight: 600;
    }}
    .accuracy-val {{
      font-size: 22px;
      font-weight: 800;
      color: var(--text-main);
      background: var(--bg-subtle);
      padding: 3px 12px;
      border-radius: 6px;
      border: 1px solid rgba(200, 159, 104, 0.3);
      min-width: 78px;
    }}
    .accuracy-elo {{
      font-size: 10.5px;
      color: var(--text-accent);
      font-weight: 600;
    }}

    /* Evaluation Graph */
    .eval-graph-wrap {{
      background: #171513;
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-sm);
      padding: 6px;
      position: relative;
    }}
    .eval-graph-svg {{
      width: 100%;
      height: 76px;
      display: block;
      cursor: pointer;
    }}

    /* Coach / Move Review Box */
    .coach-card {{
      background: #1a1714;
      border: 1px solid var(--border-subtle);
      border-left: 4px solid var(--accent-gold);
      border-radius: var(--radius-sm);
      padding: 10px 12px;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }}
    .coach-header {{
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 13.5px;
      font-weight: 700;
      color: var(--text-main);
    }}
    .coach-badge {{
      width: 24px;
      height: 24px;
      border-radius: 50%;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-size: 12px;
      font-weight: 900;
      color: #161412;
      flex-shrink: 0;
    }}
    .coach-sub {{
      font-size: 12px;
      color: var(--text-muted);
      line-height: 1.45;
    }}
    .coach-actions {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-top: 2px;
    }}
    .btn-coach {{
      background: var(--bg-subtle);
      border: 1px solid var(--border-subtle);
      color: var(--text-accent);
      font-size: 11px;
      font-weight: 600;
      padding: 5px 9px;
      border-radius: 5px;
      cursor: pointer;
      transition: all 0.18s ease;
    }}
    .btn-coach:hover {{
      border-color: var(--accent-gold);
      background: var(--bg-panel-hover);
      color: #fff6e6;
    }}
    .btn-coach.active {{
      background: rgba(200, 159, 104, 0.25);
      border-color: var(--accent-gold);
      color: #fff;
    }}

    /* Move Calculation Explorer inside Coach Card */
    .coach-calc-box {{
      display: none;
      flex-direction: column;
      gap: 6px;
      background: #141210;
      border: 1px solid var(--border-subtle);
      border-radius: 6px;
      padding: 8px 9px;
      margin-top: 2px;
    }}
    .coach-calc-box.active {{
      display: flex;
    }}
    .calc-line-group {{
      display: flex;
      flex-direction: column;
      gap: 4px;
    }}
    .calc-line-header {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 10.5px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      color: var(--text-muted);
    }}
    .calc-eval-pill {{
      font-size: 10px;
      font-weight: 800;
      color: var(--text-accent);
      background: rgba(200, 159, 104, 0.16);
      padding: 1px 6px;
      border-radius: 4px;
    }}
    .calc-chips {{
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      align-items: center;
    }}
    .calc-mnum {{
      font-size: 11px;
      color: var(--text-muted);
      font-weight: 600;
      margin-left: 2px;
    }}
    .calc-chip {{
      background: var(--bg-subtle);
      border: 1px solid transparent;
      color: var(--text-main);
      font-size: 11.5px;
      font-weight: 600;
      padding: 2px 6px;
      border-radius: 4px;
      cursor: pointer;
      transition: all 0.15s ease;
    }}
    .calc-chip:hover {{
      border-color: var(--accent-gold);
      background: var(--bg-panel-hover);
      color: #fff6e6;
    }}
    .calc-chip.active {{
      background: var(--accent-gold);
      color: #161412;
      font-weight: 800;
    }}
    .calc-preview-bar {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
      padding-top: 4px;
      border-top: 1px solid var(--border-subtle);
      font-size: 11px;
      color: var(--text-accent);
    }}

    /* Review Playback Bar */
    .review-controls {{
      display: grid;
      grid-template-columns: repeat(5, 1fr);
      gap: 6px;
    }}
    .btn-rev-nav {{
      background: var(--bg-subtle);
      border: 1px solid var(--border-subtle);
      color: var(--text-main);
      padding: 7px 0;
      border-radius: var(--radius-sm);
      font-size: 14px;
      font-weight: 700;
      cursor: pointer;
      transition: all 0.18s ease;
    }}
    .btn-rev-nav:hover {{
      border-color: var(--accent-gold);
      background: var(--bg-panel-hover);
    }}

    /* Classified Move List */
    .review-move-list {{
      max-height: 155px;
      overflow-y: auto;
      background: #171513;
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-sm);
      padding: 6px;
      font-size: 12.5px;
      display: flex;
      flex-direction: column;
      gap: 2px;
      scroll-behavior: smooth;
    }}
    .rev-move-san {{
      flex: 1;
      padding: 3px 6px;
      border-radius: 4px;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 4px;
      transition: background-color 0.15s ease;
    }}
    .rev-move-san:hover {{
      background: rgba(255, 255, 255, 0.06);
    }}
    .rev-move-san.active {{
      background: rgba(200, 159, 104, 0.3);
      color: #fff6e6;
      font-weight: 700;
    }}
    .rev-mini-badge {{
      font-size: 10px;
      font-weight: 800;
      padding: 1px 5px;
      border-radius: 10px;
      color: #161412;
      line-height: 1.3;
    }}

    /* Classification Breakdown Grid */
    .breakdown-list {{
      background: #171513;
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-sm);
      padding: 8px 10px;
      display: flex;
      flex-direction: column;
      gap: 4px;
      font-size: 11.5px;
    }}
    .breakdown-row {{
      display: grid;
      grid-template-columns: 28px 1fr 32px 32px;
      align-items: center;
      gap: 6px;
      padding: 2px 0;
    }}
    .breakdown-count {{
      text-align: center;
      font-weight: 700;
      color: var(--text-main);
    }}

    /* Classification Colors (NO GREEN, NO PURPLE) */
    .cls-brilliant {{ background-color: #4fb3c8; }}
    .cls-great     {{ background-color: #5b9bd5; }}
    .cls-best      {{ background-color: #d4af72; }}
    .cls-excellent {{ background-color: #cbb186; }}
    .cls-good      {{ background-color: #a69b8e; }}
    .cls-book      {{ background-color: #b88a58; }}
    .cls-inaccuracy{{ background-color: #e5b85d; }}
    .cls-mistake   {{ background-color: #de8344; }}
    .cls-miss      {{ background-color: #d96b52; }}
    .cls-blunder   {{ background-color: #df524c; color: #fff !important; }}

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
    @keyframes moveRowSlide {{
      from {{ opacity: 0; transform: translateX(-8px); }}
      to {{ opacity: 1; transform: translateX(0); }}
    }}
    @keyframes badgeBounce {{
      0% {{ transform: scale(0.2) rotate(-15deg); opacity: 0; }}
      65% {{ transform: scale(1.18) rotate(4deg); opacity: 1; }}
      100% {{ transform: scale(1) rotate(0deg); }}
    }}

    /* ========================================================
       2B. TOP JEEVAN KUNDU SPECTATOR MASCOT & TRASH TALK BAR
       ======================================================== */
    .mascot-banner {{
      width: 100%;
      max-width: 940px;
      display: flex;
      align-items: center;
      gap: 16px;
      padding: 10px 18px;
      border-radius: var(--radius-lg);
      background: linear-gradient(135deg, rgba(35, 30, 26, 0.96), rgba(22, 18, 15, 0.98));
      border: 1px solid rgba(200, 159, 104, 0.34);
      box-shadow: 0 10px 28px rgba(0, 0, 0, 0.44), inset 0 1px 0 rgba(240, 217, 181, 0.08);
      position: relative;
      overflow: visible;
      transition: border-color 0.35s ease, box-shadow 0.35s ease;
    }}
    #game-screen.active .mascot-banner {{
      animation: fadeUpItem 0.45s cubic-bezier(0.16, 1, 0.3, 1) both;
    }}
    .mascot-banner[data-mood="roast"],
    .mascot-banner[data-mood="win"] {{
      border-color: rgba(223, 98, 92, 0.55);
      box-shadow: 0 10px 28px rgba(223, 98, 92, 0.16), inset 0 1px 0 rgba(240, 217, 181, 0.08);
    }}
    .mascot-banner[data-mood="thinking"] {{
      border-color: rgba(217, 147, 78, 0.58);
    }}
    .mascot-banner[data-mood="shock"],
    .mascot-banner[data-mood="lose"] {{
      border-color: rgba(223, 192, 141, 0.65);
    }}

    .mascot-stage {{
      position: relative;
      width: 78px;
      height: 78px;
      flex-shrink: 0;
      border-radius: 50%;
      background: radial-gradient(circle at 50% 38%, rgba(200, 159, 104, 0.25), rgba(20, 17, 14, 0.96) 72%);
      border: 2px solid rgba(200, 159, 104, 0.58);
      box-shadow: 0 0 18px rgba(200, 159, 104, 0.22);
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      user-select: none;
      transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.25s ease;
    }}
    .mascot-stage:hover {{
      transform: scale(1.06) translateY(-1px);
      border-color: #f0d9b5;
    }}
    .mascot-stage::after {{
      content: '👀';
      position: absolute;
      bottom: -3px;
      right: -3px;
      width: 22px;
      height: 22px;
      border-radius: 50%;
      background: #1a1613;
      border: 1px solid rgba(200, 159, 104, 0.55);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 11px;
      box-shadow: 0 2px 6px rgba(0, 0, 0, 0.55);
    }}

    .mascot-svg {{
      width: 72px;
      height: 72px;
      overflow: visible;
      animation: mascotFloat 4s ease-in-out infinite;
    }}
    #mascot-pupil-l,
    #mascot-pupil-r {{
      transform: translate(var(--look-x, 0px), var(--look-y, 1.4px));
      transition: transform 0.18s cubic-bezier(0.22, 1, 0.36, 1);
    }}
    .mascot-banner[data-mood="thinking"] #mascot-pupil-l,
    .mascot-banner[data-mood="thinking"] #mascot-pupil-r {{
      animation: mascotScanEyes 1.15s ease-in-out infinite alternate;
    }}
    #mascot-eyelid-l,
    #mascot-eyelid-r {{
      transform-box: fill-box;
      transform-origin: center top;
      transform: scaleY(0);
      transition: transform 0.08s ease;
    }}
    .mascot-banner.is-blinking #mascot-eyelid-l,
    .mascot-banner.is-blinking #mascot-eyelid-r {{
      transform: scaleY(1);
    }}
    #mascot-brow-l,
    #mascot-brow-r {{
      transform-box: fill-box;
      transform-origin: center;
      transition: transform 0.25s ease;
    }}
    .mascot-banner[data-mood="roast"] #mascot-brow-l {{
      transform: translateY(0.8px) rotate(10deg);
    }}
    .mascot-banner[data-mood="roast"] #mascot-brow-r {{
      transform: translateY(-1.6px) rotate(-8deg);
    }}
    .mascot-banner[data-mood="thinking"] #mascot-brow-l {{
      transform: translateY(1.2px) rotate(12deg);
    }}
    .mascot-banner[data-mood="thinking"] #mascot-brow-r {{
      transform: translateY(1.2px) rotate(-12deg);
    }}
    .mascot-banner[data-mood="shock"] #mascot-brow-l,
    .mascot-banner[data-mood="shock"] #mascot-brow-r,
    .mascot-banner[data-mood="lose"] #mascot-brow-l,
    .mascot-banner[data-mood="lose"] #mascot-brow-r {{
      transform: translateY(-2.4px);
    }}

    #mascot-crown {{
      transform-box: fill-box;
      transform-origin: center bottom;
      animation: mascotCrownBob 3.6s ease-in-out infinite;
    }}
    #mascot-mouth-group {{
      transform-box: fill-box;
      transform-origin: center;
    }}
    .mascot-banner.is-talking #mascot-mouth-group {{
      animation: mascotTalk 0.22s ease-in-out infinite alternate;
    }}

    .mascot-mouth-shape {{ display: none; }}
    .mascot-banner[data-mood="watching"] .mouth-smirk,
    .mascot-banner[data-mood="roast"] .mouth-smirk {{ display: block; }}
    .mascot-banner[data-mood="win"] .mouth-laugh {{ display: block; }}
    .mascot-banner[data-mood="thinking"] .mouth-focus {{ display: block; }}
    .mascot-banner[data-mood="shock"] .mouth-shock,
    .mascot-banner[data-mood="lose"] .mouth-shock {{ display: block; }}

    .mascot-bubble {{
      flex: 1;
      min-width: 0;
      position: relative;
      background: rgba(20, 17, 14, 0.9);
      border: 1px solid rgba(200, 159, 104, 0.28);
      border-radius: var(--radius-md);
      padding: 10px 14px;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }}
    .mascot-bubble::before {{
      content: '';
      position: absolute;
      left: -8px;
      top: 50%;
      width: 14px;
      height: 14px;
      background: rgba(20, 17, 14, 0.95);
      border-left: 1px solid rgba(200, 159, 104, 0.28);
      border-bottom: 1px solid rgba(200, 159, 104, 0.28);
      transform: translateY(-50%) rotate(45deg);
    }}
    .mascot-meta-row {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      flex-wrap: wrap;
    }}
    .mascot-title-group {{
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }}
    .mascot-name-pill {{
      font-size: 11px;
      font-weight: 800;
      letter-spacing: 0.9px;
      text-transform: uppercase;
      color: var(--text-accent);
    }}

    .mascot-quote-line {{
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 14px;
      font-weight: 500;
      line-height: 1.4;
      color: #f7efe2;
    }}
    .mascot-quote-emoji {{
      font-size: 17px;
      flex-shrink: 0;
    }}
    .mascot-quote-line.pop {{
      animation: fadeUpItem 0.26s ease both;
    }}

    @keyframes mascotFloat {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-2.5px); }}
    }}
    @keyframes mascotCrownBob {{
      0%, 100% {{ transform: rotate(-7deg) translateY(0px); }}
      50% {{ transform: rotate(-3deg) translateY(-1.2px); }}
    }}
    @keyframes mascotScanEyes {{
      0% {{ transform: translate(-2.6px, 1.5px); }}
      50% {{ transform: translate(0px, 2.2px); }}
      100% {{ transform: translate(2.6px, 1.5px); }}
    }}
    @keyframes mascotTalk {{
      from {{ transform: scaleY(0.88); }}
      to {{ transform: scaleY(1.22); }}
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
    @media (max-width: 600px) {{
      .mascot-banner {{
        gap: 12px;
        padding: 10px 12px;
      }}
      .mascot-stage {{
        width: 64px;
        height: 64px;
      }}
      .mascot-svg {{
        width: 58px;
        height: 58px;
      }}
      .mascot-quote-line {{
        font-size: 12.5px;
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
          Powered by Jeevan's Supreme Neural Chess Engine. Instant Grandmaster precision &amp; official FIDE rules.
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

      <!-- TOP SPECTATOR MASCOT: JEEVAN KUNDU TRASH TALKING -->
      <section class="mascot-banner" id="jeevan-mascot-banner" data-mood="roast" aria-label="Jeevan Kundu Mascot">
        <div class="mascot-stage" id="mascot-stage" title="Click Jeevan Kundu for more trash talk">
          <svg class="mascot-svg" id="jeevan-mascot-svg" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
            <defs>
              <linearGradient id="jkSkin" x1="0%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" stop-color="#df9e72"/>
                <stop offset="100%" stop-color="#be7b50"/>
              </linearGradient>
              <linearGradient id="jkCoat" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="#352d26"/>
                <stop offset="100%" stop-color="#191512"/>
              </linearGradient>
              <linearGradient id="jkGold" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="#f7dfb3"/>
                <stop offset="100%" stop-color="#c39557"/>
              </linearGradient>
              <clipPath id="jkEyeClipL">
                <ellipse cx="40.5" cy="50.5" rx="5.3" ry="4.4"/>
              </clipPath>
              <clipPath id="jkEyeClipR">
                <ellipse cx="59.5" cy="50.5" rx="5.3" ry="4.4"/>
              </clipPath>
            </defs>

            <!-- Shoulders & Jacket -->
            <path d="M16 95 C18 76, 32 71, 50 71 C68 71, 82 76, 84 95 Z" fill="url(#jkCoat)" stroke="#201a16" stroke-width="2"/>
            <!-- Gold Collar Lapels -->
            <path d="M35 72 L50 85 L65 72" fill="none" stroke="url(#jkGold)" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
            <circle cx="50" cy="87.5" r="2.1" fill="#dfc08d"/>

            <!-- Neck -->
            <path d="M43 65 L43 76 Q50 80 57 76 L57 65 Z" fill="#b9774d"/>

            <!-- Ears -->
            <ellipse cx="27" cy="53" rx="4.2" ry="6.2" fill="#c9865c" stroke="#201a16" stroke-width="1.6"/>
            <ellipse cx="73" cy="53" rx="4.2" ry="6.2" fill="#c9865c" stroke="#201a16" stroke-width="1.6"/>

            <!-- Head -->
            <path d="M29 44 C29 29, 71 29, 71 44 C71 61, 61 70, 50 70 C39 70, 29 61, 29 44 Z" fill="url(#jkSkin)" stroke="#201a16" stroke-width="1.8"/>

            <!-- Hair (Styled Dark Waves) -->
            <path d="M27 45 C25 27, 42 20, 55 21 C68 22, 74 30, 73 45 C71 36, 63 32, 51 34 C40 36, 32 38, 27 45 Z" fill="#1b1613" stroke="#120f0d" stroke-width="1.5"/>
            <path d="M36 27 Q50 23 63 29" fill="none" stroke="#3a3029" stroke-width="1.8" stroke-linecap="round"/>

            <!-- Tilted Mini Grandmaster Crown -->
            <g id="mascot-crown">
              <path d="M37 22 L39 11 L46 16 L51 8 L56 16 L63 11 L65 22 Z" fill="url(#jkGold)" stroke="#26201b" stroke-width="1.4" stroke-linejoin="round"/>
              <circle cx="51" cy="17.5" r="1.7" fill="#df625c"/>
            </g>

            <!-- Expressive Eyebrows -->
            <path id="mascot-brow-l" d="M34.5 43.5 Q40.5 40.5 45.5 43.2" fill="none" stroke="#1a1410" stroke-width="2.3" stroke-linecap="round"/>
            <path id="mascot-brow-r" d="M54.5 43.2 Q59.5 40.5 65.5 43.5" fill="none" stroke="#1a1410" stroke-width="2.3" stroke-linecap="round"/>

            <!-- Left Eye (Watching Board) -->
            <ellipse cx="40.5" cy="50.5" rx="5.3" ry="4.4" fill="#fbf7ef" stroke="#201a16" stroke-width="1.2"/>
            <g clip-path="url(#jkEyeClipL)">
              <g id="mascot-pupil-l">
                <circle cx="40.5" cy="50.5" r="2.65" fill="#1d1713"/>
                <circle cx="39.5" cy="49.4" r="0.9" fill="#fff8eb"/>
              </g>
              <rect id="mascot-eyelid-l" x="34" y="45" width="13" height="11" fill="#c9865c"/>
            </g>

            <!-- Right Eye (Watching Board) -->
            <ellipse cx="59.5" cy="50.5" rx="5.3" ry="4.4" fill="#fbf7ef" stroke="#201a16" stroke-width="1.2"/>
            <g clip-path="url(#jkEyeClipR)">
              <g id="mascot-pupil-r">
                <circle cx="59.5" cy="50.5" r="2.65" fill="#1d1713"/>
                <circle cx="58.5" cy="49.4" r="0.9" fill="#fff8eb"/>
              </g>
              <rect id="mascot-eyelid-r" x="53" y="45" width="13" height="11" fill="#c9865c"/>
            </g>

            <!-- Nose & Subtle Stubble Contour -->
            <path d="M50 51 L48.5 56.5 Q50 57.8 52 56.8" fill="none" stroke="#9d5f3b" stroke-width="1.5" stroke-linecap="round"/>

            <!-- Expressive Animated Mouth -->
            <g id="mascot-mouth-group">
              <path class="mascot-mouth-shape mouth-smirk" d="M43 61.5 Q50 64.5 58 59.5" fill="none" stroke="#261b14" stroke-width="2.2" stroke-linecap="round"/>
              <path class="mascot-mouth-shape mouth-laugh" d="M42 60 Q50 68 58 60 Z" fill="#fbf7ef" stroke="#261b14" stroke-width="1.8" stroke-linejoin="round"/>
              <path class="mascot-mouth-shape mouth-focus" d="M44.5 62.2 Q50 61.2 55.5 62.2" fill="none" stroke="#261b14" stroke-width="2.1" stroke-linecap="round"/>
              <ellipse class="mascot-mouth-shape mouth-shock" cx="50" cy="62.2" rx="3.4" ry="4.1" fill="#47231c" stroke="#261b14" stroke-width="1.7"/>
            </g>
          </svg>
        </div>

        <div class="mascot-bubble" id="mascot-speech-bubble">
          <div class="mascot-meta-row">
            <div class="mascot-title-group">
              <span class="mascot-name-pill">Jeevan Kundu</span>
            </div>
          </div>
          <div class="mascot-quote-line" id="mascot-quote-line">
            <span class="mascot-quote-emoji" id="mascot-quote-emoji">😏</span>
            <span id="mascot-quote">"Alright challenger, make your move. Let's see what you've got."</span>
          </div>
        </div>
      </section>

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
                <div class="player-sub">Grandmaster • Supreme Mind</div>
                <div class="captured-row" id="opponent-captured-row">
                  <span class="material-pill" id="opponent-material-pill" title="FIDE &amp; Chess.com values: P=1, N=3, B=3, R=5, Q=9">39 pts • 16 pcs</span>
                  <span class="captured-strip" id="opponent-captured-strip"></span>
                  <span class="material-adv" id="opponent-material-adv" style="display:none;"></span>
                </div>
              </div>
            </div>
            <div class="clock-badge" id="opponent-clock">10:00</div>
          </div>

          <!-- Board Area + Evaluation Bar -->
          <div class="board-row">
            <div class="eval-bar" id="eval-bar" title="Position Evaluation">
              <div class="eval-bar-fill from-bottom" id="eval-bar-fill" style="height: 50%;"></div>
              <div class="eval-bar-label bottom" id="eval-bar-label">0.0</div>
            </div>
            <div class="board-wrapper" id="board-wrapper">
              <div class="chessboard" id="board"></div>
              <svg class="board-arrow-svg" id="board-arrow-svg" viewBox="0 0 800 800" aria-hidden="true"></svg>
            </div>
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
                <div class="captured-row" id="user-captured-row">
                  <span class="material-pill" id="user-material-pill" title="FIDE &amp; Chess.com values: P=1, N=3, B=3, R=5, Q=9">39 pts • 16 pcs</span>
                  <span class="captured-strip" id="user-captured-strip"></span>
                  <span class="material-adv" id="user-material-adv" style="display:none;"></span>
                </div>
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
            <div id="engine-status-badge" style="font-size: 11px; color: var(--text-muted);">Jeevan Kundu Loading...</div>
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
            <button class="btn-action btn-hint" id="btn-hint" title="Recommend best move (4 per match)">
              <span class="act-icon">💡</span> Hint (<span id="hint-count">4</span>/4)
            </button>
            <button class="btn-action btn-danger" id="btn-resign" title="Resign game to Jeevan Kundu">
              <span class="act-icon">⚐</span> Resign
            </button>
          </div>

        </div>

        <!-- Right: Sidebar with Moves / Game Review -->
        <div class="sidebar-column">
          <div class="sidebar-card" id="sidebar-play-panel">
            <div class="sidebar-title">
              <span>Move History</span>
              <span id="sidebar-tc-badge" style="font-size: 11px; color: var(--text-accent);">10+0 Rapid</span>
            </div>
            <div class="move-list-box" id="move-list-box"></div>
            <button class="btn-review-trigger" id="btn-open-review" disabled title="Analyze game move-by-move">
              <span>🔍</span> Game Review
            </button>
            <div class="sidebar-footer">
              <button class="btn-small" id="btn-copy-pgn" title="Copy PGN notation">Copy PGN</button>
              <button class="btn-small" id="btn-copy-fen" title="Copy FEN string">Copy FEN</button>
            </div>
            <div style="font-size: 11px; color: var(--text-muted); text-align: center; padding-top: 2px;">
              Piece Values (FIDE / Chess.com): ♟ 1 • ♞ 3 • ♝ 3 • ♜ 5 • ♛ 9
            </div>
          </div>

          <!-- Chess.com-style Game Review Panel -->
          <div class="sidebar-card" id="sidebar-review-panel">
            <div class="sidebar-title">
              <span>🔍 Game Review</span>
              <button class="btn-small" id="btn-exit-review" title="Return to match view">Exit Review</button>
            </div>

            <div class="review-progress-box" id="review-progress-box">
              <div class="review-progress-label">
                <span id="review-progress-text">Analyzing match...</span>
                <span id="review-progress-pct">0%</span>
              </div>
              <div class="review-progress-track">
                <div class="review-progress-fill" id="review-progress-fill"></div>
              </div>
            </div>

            <div class="accuracy-grid" id="review-accuracy-grid">
              <div class="accuracy-card">
                <div class="accuracy-who" id="rev-user-label">You</div>
                <div class="accuracy-val" id="rev-user-acc">--%</div>
                <div class="accuracy-elo" id="rev-user-elo">Est. --</div>
              </div>
              <div class="accuracy-card">
                <div class="accuracy-who" id="rev-jeevan-label">Jeevan Kundu</div>
                <div class="accuracy-val" id="rev-jeevan-acc">--%</div>
                <div class="accuracy-elo" id="rev-jeevan-elo">Est. --</div>
              </div>
            </div>

            <div class="eval-graph-wrap" title="Click anywhere on the evaluation graph to jump to that move">
              <svg class="eval-graph-svg" id="review-eval-graph" viewBox="0 0 300 76" preserveAspectRatio="none"></svg>
            </div>

            <div class="coach-card" id="review-coach-card">
              <div class="coach-header">
                <span class="coach-badge cls-book" id="coach-badge">★</span>
                <span id="coach-title">Game Start</span>
              </div>
              <div class="coach-sub" id="coach-desc">Step through moves or press Play to review the match.</div>
              <div class="coach-calc-box" id="coach-calc-box"></div>
              <div class="coach-actions" id="coach-actions">
                <button class="btn-coach" id="btn-coach-best" style="display:none;">Show Best Move</button>
                <button class="btn-coach" id="btn-coach-retry" style="display:none;">Retry Move</button>
                <button class="btn-coach" id="btn-coach-next-mistake" style="display:none;">Next Mistake →</button>
              </div>
            </div>

            <div class="review-controls">
              <button class="btn-rev-nav" id="rev-first" title="Start position">|&lt;</button>
              <button class="btn-rev-nav" id="rev-prev" title="Previous move (Left Arrow)">&lt;</button>
              <button class="btn-rev-nav" id="rev-play" title="Auto-play game">▶</button>
              <button class="btn-rev-nav" id="rev-next" title="Next move (Right Arrow)">&gt;</button>
              <button class="btn-rev-nav" id="rev-last" title="Final position">&gt;|</button>
            </div>

            <div class="review-move-list" id="review-move-list"></div>

            <div class="breakdown-list" id="review-breakdown-list"></div>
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
        <button class="btn-play" id="btn-start-game-review">🔍 Game Review</button>
        <button class="btn-action" id="btn-play-again">Play Again</button>
        <button class="btn-action" onclick="document.getElementById('result-modal').classList.remove('active')">Close</button>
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
     * Chess Engine Controller (1.5s - 2.5s realistic Grandmaster pacing, Skill Level 20 accuracy)
     */
    class ChessEngineController {{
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
        this.pendingMoveTimer = null;
        this.searchStartedAt = 0;
        this.targetTotalMs = 1800;
        this.engineFlavor = 'stockfish-19-lite-single.js';
        this.readyCallbacks = [];
        // Game Review / MultiPV analysis state
        this.analyzeState = null;
        this.currentMultiPV = 1;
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
              console.warn("Engine worker notice:", err);
              if (this.engineFlavor !== 'stockfish-19-asm.js') {{
                console.log("Switching to fallback engine...");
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
                  const label = 'Jeevan Kundu Ready';
                  if (this.onStatusChange) this.onStatusChange(label);
                  while (this.readyCallbacks.length > 0) {{
                    const cb = this.readyCallbacks.shift();
                    try {{ cb(); }} catch(err) {{ console.error(err); }}
                  }}
                  resolve(true);
                }} else if (this.analyzeState && msg.startsWith('info ')) {{
                  this.captureAnalysisInfo(msg);
                }} else if (msg.startsWith('bestmove')) {{
                  if (this.analyzeState) {{
                    this.resolveAnalysis(msg);
                  }} else {{
                    this.handleBestMove(msg);
                  }}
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
          alertText.innerHTML = `<strong>Browser Security Notice:</strong> For the chess neural engine to load without local origin restrictions, run <code>start.bat</code> or <code>python server.py</code> at <strong>http://localhost:8080</strong>.`;
        }}
      }}

      newGame() {{
        this.currentRequestId++;
        this.isThinking = false;
        this.cancelAnalysis();
        if (this.watchdogTimer) clearTimeout(this.watchdogTimer);
        if (this.pendingMoveTimer) {{ clearTimeout(this.pendingMoveTimer); this.pendingMoveTimer = null; }}
        if (this.worker && this.hasUciOk) {{
          this.isReady = false;
          this.worker.postMessage('stop');
          if (this.currentMultiPV !== 1) {{
            this.currentMultiPV = 1;
            this.worker.postMessage('setoption name MultiPV value 1');
          }}
          this.worker.postMessage('ucinewgame');
          this.worker.postMessage('isready');
        }}
      }}

      searchMove(uciMoves, fen, options = {{}}) {{
        const reqId = ++this.currentRequestId;
        this.isThinking = true;
        if (this.pendingMoveTimer) {{ clearTimeout(this.pendingMoveTimer); this.pendingMoveTimer = null; }}

        // Realistic 1.5s - 2.5s pacing per move (scales safely if <3.5s left on clock)
        let targetTotalMs = 1550 + Math.floor(Math.random() * 900);
        if (!options.isUnlimited && options.aiRemainingMs !== undefined && options.aiRemainingMs < 3500) {{
          targetTotalMs = Math.max(250, Math.floor(options.aiRemainingMs * 0.4));
        }}

        this.whenReady(() => {{
          // Ignore if a newer request or stop() superseded this while waiting for readyok
          if (!this.worker || reqId !== this.currentRequestId || !this.isThinking) return;

          this.activeRequestId = reqId;
          this.searchStartedAt = performance.now();
          this.targetTotalMs = targetTotalMs;
          if (this.watchdogTimer) clearTimeout(this.watchdogTimer);

          // Full UCI move history preserves repetition detection and search heuristics
          if (Array.isArray(uciMoves) && uciMoves.length > 0) {{
            this.worker.postMessage('position startpos moves ' + uciMoves.join(' '));
          }} else if (Array.isArray(uciMoves) && uciMoves.length === 0) {{
            this.worker.postMessage('position startpos');
          }} else {{
            this.worker.postMessage('position fen ' + fen);
          }}

          // Use ~1.4s - 2.0s of engine search inside the 1.5s - 2.5s window for deep Grandmaster accuracy
          const thinkMs = Math.max(120, Math.min(2000, targetTotalMs - 140));
          this.worker.postMessage(`go movetime ${{thinkMs}}`);

          // Hard watchdog so the bot can never freeze
          this.watchdogTimer = setTimeout(() => {{
            if (this.isThinking && this.activeRequestId === reqId) {{
              this.worker.postMessage('stop');
            }}
          }}, targetTotalMs + 2000);
        }});
      }}

      stop() {{
        this.currentRequestId++;
        this.isThinking = false;
        this.cancelAnalysis();
        if (this.watchdogTimer) clearTimeout(this.watchdogTimer);
        if (this.pendingMoveTimer) {{ clearTimeout(this.pendingMoveTimer); this.pendingMoveTimer = null; }}
        if (this.worker) this.worker.postMessage('stop');
      }}

      handleBestMove(msg) {{
        if (!this.isThinking || this.activeRequestId !== this.currentRequestId) return;
        const reqId = this.activeRequestId;
        if (this.watchdogTimer) clearTimeout(this.watchdogTimer);

        const parts = msg.split(' ');
        const moveStr = parts[1];
        if (!moveStr || moveStr === '(none)') {{
          this.isThinking = false;
          return;
        }}

        const from = moveStr.slice(0, 2);
        const to = moveStr.slice(2, 4);
        const promotion = moveStr.length > 4 ? moveStr[4].toLowerCase() : undefined;

        const dispatchMove = () => {{
          if (!this.isThinking || this.currentRequestId !== reqId) return;
          this.isThinking = false;
          this.pendingMoveTimer = null;
          if (this.onBestMove) {{
            this.onBestMove({{ from, to, promotion, uci: moveStr }});
          }}
        }};

        const elapsed = performance.now() - this.searchStartedAt;
        const remainingDelay = Math.max(0, this.targetTotalMs - elapsed);
        if (remainingDelay > 15) {{
          this.pendingMoveTimer = setTimeout(dispatchMove, remainingDelay);
        }} else {{
          dispatchMove();
        }}
      }}

      setMultiPV(n) {{
        if (!this.worker || !this.hasUciOk || this.currentMultiPV === n) return;
        this.currentMultiPV = n;
        this.worker.postMessage('setoption name MultiPV value ' + n);
      }}

      cancelAnalysis() {{
        if (this.analyzeState) {{
          const st = this.analyzeState;
          this.analyzeState = null;
          if (st.timer) clearTimeout(st.timer);
          if (this.worker) this.worker.postMessage('stop');
          st.resolve(null);
        }}
      }}

      analyzePosition(uciMoves, movetimeMs = 60) {{
        return new Promise((resolve) => {{
          this.whenReady(() => {{
            if (!this.worker) return resolve(null);
            if (this.analyzeState) this.cancelAnalysis();

            const state = {{
              pvs: {{}},
              resolve,
              timer: null
            }};
            this.analyzeState = state;

            if (uciMoves && uciMoves.length > 0) {{
              this.worker.postMessage('position startpos moves ' + uciMoves.join(' '));
            }} else {{
              this.worker.postMessage('position startpos');
            }}

            this.worker.postMessage(`go movetime ${{movetimeMs}}`);
            state.timer = setTimeout(() => {{
              if (this.analyzeState === state) {{
                this.worker.postMessage('stop');
              }}
            }}, Math.max(800, movetimeMs + 600));
          }});
        }});
      }}

      captureAnalysisInfo(msg) {{
        const st = this.analyzeState;
        if (!st) return;
        const depthMatch = msg.match(/\\bdepth (\\d+)/);
        const mpvMatch = msg.match(/\\bmultipv (\\d+)/);
        const scoreMatch = msg.match(/\\bscore (cp|mate) (-?\\d+)/);
        const pvMatch = msg.match(/\\bpv (.+)$/);
        if (!scoreMatch || !pvMatch) return;

        const mpv = mpvMatch ? parseInt(mpvMatch[1], 10) : 1;
        const depth = depthMatch ? parseInt(depthMatch[1], 10) : 0;
        const isMate = scoreMatch[1] === 'mate';
        const val = parseInt(scoreMatch[2], 10);
        const pvMoves = pvMatch[1].trim().split(/\\s+/);

        let cp = val;
        if (isMate) {{
          if (val > 0) cp = 10000 - val * 10;
          else if (val < 0) cp = -10000 - val * 10;
          else cp = -10000;
        }}

        const existing = st.pvs[mpv];
        if (!existing || depth >= existing.depth) {{
          st.pvs[mpv] = {{
            depth,
            cp,
            isMate,
            mateIn: isMate ? val : null,
            move: pvMoves[0],
            pv: pvMoves
          }};
        }}
      }}

      resolveAnalysis(msg) {{
        const st = this.analyzeState;
        if (!st) return;
        this.analyzeState = null;
        if (st.timer) clearTimeout(st.timer);
        const parts = msg.split(' ');
        const bestmove = (parts[1] && parts[1] !== '(none)') ? parts[1] : null;
        st.resolve({{
          pv1: st.pvs[1] || null,
          pv2: st.pvs[2] || null,
          bestmove
        }});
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
     * Chess.com-style Game Review Manager
     */
    const REVIEW_CLASS_META = {{
      brilliant:  {{ icon: '!!', label: 'Brilliant',  cls: 'cls-brilliant',  color: '#4fb3c8' }},
      great:      {{ icon: '!',  label: 'Great',      cls: 'cls-great',      color: '#5b9bd5' }},
      best:       {{ icon: '★',  label: 'Best',       cls: 'cls-best',       color: '#d4af72' }},
      excellent:  {{ icon: '✓',  label: 'Excellent',  cls: 'cls-excellent',  color: '#cbb186' }},
      good:       {{ icon: '○',  label: 'Good',       cls: 'cls-good',       color: '#a69b8e' }},
      book:       {{ icon: '📖', label: 'Book',       cls: 'cls-book',       color: '#b88a58' }},
      inaccuracy: {{ icon: '?!', label: 'Inaccuracy', cls: 'cls-inaccuracy', color: '#e5b85d' }},
      mistake:    {{ icon: '?',  label: 'Mistake',    cls: 'cls-mistake',    color: '#de8344' }},
      miss:       {{ icon: '✕',  label: 'Miss',       cls: 'cls-miss',       color: '#d96b52' }},
      blunder:    {{ icon: '??', label: 'Blunder',    cls: 'cls-blunder',    color: '#df524c' }}
    }};

    const OPENING_BOOK = {{
      'e2e4': "King's Pawn Opening",
      'e2e4 e7e5': "Open Game",
      'e2e4 e7e5 g1f3': "King's Knight Opening",
      'e2e4 e7e5 g1f3 b8c6': "Open Game",
      'e2e4 e7e5 g1f3 b8c6 f1b5': "Ruy Lopez",
      'e2e4 e7e5 g1f3 b8c6 f1b5 a7a6': "Ruy Lopez: Morphy Defense",
      'e2e4 e7e5 g1f3 b8c6 f1c4': "Italian Game",
      'e2e4 e7e5 g1f3 b8c6 f1c4 f8c5': "Giuoco Piano",
      'e2e4 e7e5 g1f3 b8c6 f1c4 g8f6': "Two Knights Defense",
      'e2e4 e7e5 g1f3 b8c6 d2d4': "Scotch Game",
      'e2e4 e7e5 g1f3 g8f6': "Petrov's Defense",
      'e2e4 c7c5': "Sicilian Defense",
      'e2e4 c7c5 g1f3': "Sicilian Defense",
      'e2e4 c7c5 g1f3 d7d6': "Sicilian Defense",
      'e2e4 c7c5 g1f3 b8c6': "Sicilian Defense",
      'e2e4 c7c5 g1f3 e7e6': "Sicilian Defense",
      'e2e4 e7e6': "French Defense",
      'e2e4 e7e6 d2d4 d7d5': "French Defense",
      'e2e4 c7c6': "Caro-Kann Defense",
      'e2e4 c7c6 d2d4 d7d5': "Caro-Kann Defense",
      'e2e4 d7d5': "Scandinavian Defense",
      'e2e4 g8f6': "Alekhine's Defense",
      'd2d4': "Queen's Pawn Opening",
      'd2d4 d7d5': "Closed Game",
      'd2d4 d7d5 c2c4': "Queen's Gambit",
      'd2d4 d7d5 c2c4 e7e6': "Queen's Gambit Declined",
      'd2d4 d7d5 c2c4 c7c6': "Slav Defense",
      'd2d4 d7d5 c2c4 d5c4': "Queen's Gambit Accepted",
      'd2d4 d7d5 c1f4': "London System",
      'd2d4 g8f6': "Indian Defense",
      'd2d4 g8f6 c2c4': "Indian Game",
      'd2d4 g8f6 c2c4 e7e6': "Indian Game",
      'd2d4 g8f6 c2c4 g7g6': "King's Indian Defense",
      'c2c4': "English Opening",
      'g1f3': "Réti Opening"
    }};

    class GameReviewManager {{
      constructor(app) {{
        this.app = app;
        this.isActive = false;
        this.isAnalyzing = false;
        this.cancelFlag = false;
        this.moves = [];          // verbose history of played game
        this.evals = [];          // position evals 0..N (in White's perspective)
        this.moveItems = [];      // classified move data for plies 1..N
        this.currentPly = 0;      // 0..N
        this.displayChess = new Chess();
        this.showBestOverlay = false;
        this.isRetryMode = false;
        this.isCheckingRetry = false;
        this.retryColor = 'w';
        this.retryResultText = '';
        this.previewLine = null; // {{ key, steps, stepIdx }}
        this.autoPlayTimer = null;

        this.bindEvents();
      }}

      bindEvents() {{
        document.getElementById('rev-first').addEventListener('click', () => this.goToPly(0));
        document.getElementById('rev-prev').addEventListener('click', () => this.goToPly(this.currentPly - 1));
        document.getElementById('rev-next').addEventListener('click', () => this.goToPly(this.currentPly + 1));
        document.getElementById('rev-last').addEventListener('click', () => this.goToPly(this.moves.length));
        document.getElementById('rev-play').addEventListener('click', () => this.toggleAutoPlay());

        document.getElementById('btn-coach-best').addEventListener('click', () => {{
          this.showBestOverlay = !this.showBestOverlay;
          document.getElementById('btn-coach-best').classList.toggle('active', this.showBestOverlay);
          this.renderBoardArrows();
        }});

        document.getElementById('btn-coach-retry').addEventListener('click', () => {{
          this.toggleRetryMode();
        }});

        document.getElementById('btn-coach-next-mistake').addEventListener('click', () => {{
          this.jumpToNextMistake();
        }});

        document.getElementById('review-eval-graph').addEventListener('click', (e) => {{
          if (!this.moves.length) return;
          const rect = e.currentTarget.getBoundingClientRect();
          const ratio = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
          const targetPly = Math.round(ratio * this.moves.length);
          this.goToPly(targetPly);
        }});

        window.addEventListener('keydown', (e) => {{
          if (!this.isActive) return;
          if (e.key === 'ArrowLeft') {{
            e.preventDefault();
            this.goToPly(this.currentPly - 1);
          }} else if (e.key === 'ArrowRight') {{
            e.preventDefault();
            this.goToPly(this.currentPly + 1);
          }} else if (e.key === 'Home') {{
            e.preventDefault();
            this.goToPly(0);
          }} else if (e.key === 'End') {{
            e.preventDefault();
            this.goToPly(this.moves.length);
          }}
        }});
      }}

      cpToWinPct(cp) {{
        const clamped = Math.max(-10000, Math.min(10000, cp));
        return 50 + 50 * (2 / (1 + Math.exp(-0.00368208 * clamped)) - 1);
      }}

      calcMoveAccuracy(winBefore, winAfter) {{
        const loss = Math.max(0, winBefore - winAfter);
        return Math.min(100, Math.max(0, 103.1668 * Math.exp(-0.04354 * loss) - 3.1669));
      }}

      calcEstimatedElo(avgAcc) {{
        if (avgAcc === null) return '--';
        // Smooth CAPS-style mapping from accuracy % to Elo rating
        const elo = Math.round(450 + Math.pow(Math.max(0, avgAcc) / 100, 2.3) * 2650);
        return Math.min(3150, Math.max(400, elo));
      }}

      formatEval(ev) {{
        if (!ev) return '0.0';
        if (ev.isMate) {{
          if (ev.mateIn === 0) return 'M';
          return (ev.mateIn > 0 ? '+M' : '-M') + Math.abs(ev.mateIn);
        }}
        const pawns = ev.whiteCp / 100;
        return (pawns >= 0 ? '+' : '') + pawns.toFixed(1);
      }}

      getMaterialScore(chessInst, color) {{
        const vals = {{ p: 1, n: 3, b: 3, r: 5, q: 9, k: 0 }};
        let sum = 0;
        const board = chessInst.board();
        for (let r = 0; r < 8; r++) {{
          for (let f = 0; f < 8; f++) {{
            const p = board[r][f];
            if (p && p.color === color) sum += vals[p.type] || 0;
          }}
        }}
        return sum;
      }}

      uciToSan(fen, uciMove) {{
        if (!uciMove) return '';
        try {{
          const tmp = new Chess(fen);
          const res = tmp.move({{
            from: uciMove.slice(0, 2),
            to: uciMove.slice(2, 4),
            promotion: uciMove.length > 4 ? uciMove[4] : undefined
          }});
          return res ? res.san : uciMove;
        }} catch(e) {{
          return uciMove;
        }}
      }}

      async start() {{
        const history = this.app.chess.history({{ verbose: true }});
        if (!history.length) {{
          showToast("Play at least one move first to review the game.");
          return;
        }}

        this.stopAutoPlay();
        this.app.engine.stop();
        this.app.clearHint(false);
        this.isActive = true;
        this.app.updateHintButton();
        this.isAnalyzing = true;
        this.cancelFlag = false;
        this.isRetryMode = false;
        this.showBestOverlay = false;

        this.moves = history;
        this.evals = new Array(history.length + 1).fill(null);
        this.moveItems = new Array(history.length).fill(null);
        this.currentPly = history.length;

        // UI switching
        document.getElementById('result-modal').classList.remove('active');
        document.getElementById('sidebar-play-panel').style.display = 'none';
        document.getElementById('sidebar-review-panel').classList.add('active');
        document.getElementById('eval-bar').classList.add('active');
        document.getElementById('review-progress-box').style.display = 'flex';
        document.getElementById('rev-user-label').textContent = this.app.userColor === 'w' ? 'You (White)' : 'You (Black)';
        document.getElementById('rev-jeevan-label').textContent = this.app.userColor === 'w' ? 'Jeevan (Black)' : 'Jeevan (White)';
        document.getElementById('rev-user-acc').textContent = '...';
        document.getElementById('rev-jeevan-acc').textContent = '...';
        document.getElementById('rev-user-elo').textContent = 'Analyzing';
        document.getElementById('rev-jeevan-elo').textContent = 'Analyzing';

        if (this.app.mascot) {{
          this.app.mascot.onReviewStart();
        }}
        this.syncBoardToPly(this.currentPly);
        this.renderBreakdown();
        this.renderMoveList();
        this.renderEvalGraph();

        // Enable MultiPV 2 for Great/Best move comparison
        this.app.engine.setMultiPV(2);

        const simChess = new Chess();
        const totalPositions = this.moves.length + 1;

        for (let ply = 0; ply <= this.moves.length; ply++) {{
          if (this.cancelFlag || !this.isActive) return;

          const uciPrefix = this.moves.slice(0, ply).map(m => m.from + m.to + (m.promotion || ''));
          const turn = simChess.turn(); // 'w' or 'b'

          let evalObj;
          if (simChess.isCheckmate()) {{
            const whiteCp = turn === 'w' ? -10000 : 10000;
            evalObj = {{ whiteCp, isMate: true, mateIn: 0, pv1: null, pv2: null }};
          }} else if (simChess.isDraw() || simChess.isStalemate()) {{
            evalObj = {{ whiteCp: 0, isMate: false, mateIn: null, pv1: null, pv2: null }};
          }} else {{
            const res = await this.app.engine.analyzePosition(uciPrefix, 85);
            if (this.cancelFlag || !this.isActive || !res) return;
            const pv1 = res.pv1;
            const pv2 = res.pv2;
            const sign = turn === 'w' ? 1 : -1;
            const whiteCp = pv1 ? pv1.cp * sign : 0;
            const isMate = pv1 ? pv1.isMate : false;
            const mateIn = (pv1 && pv1.isMate) ? pv1.mateIn * sign : null;
            evalObj = {{
              whiteCp,
              isMate,
              mateIn,
              pv1: pv1 ? {{ ...pv1, whiteCp: pv1.cp * sign }} : null,
              pv2: pv2 ? {{ ...pv2, whiteCp: pv2.cp * sign }} : null,
              fen: simChess.fen()
            }};
          }}

          this.evals[ply] = evalObj;

          // Classify move ply (1..N) once both before (ply-1) and after (ply) exist
          if (ply > 0) {{
            this.classifyMove(ply - 1);
          }}

          // Update progress UI
          const pct = Math.round(((ply + 1) / totalPositions) * 100);
          document.getElementById('review-progress-fill').style.width = pct + '%';
          document.getElementById('review-progress-pct').textContent = pct + '%';
          document.getElementById('review-progress-text').textContent = `Analyzing move ${{ply}}/${{this.moves.length}}...`;

          this.updateAccuracyUI();
          this.renderEvalGraph();
          this.renderMoveList();
          this.renderBreakdown();
          if (this.currentPly === ply || this.currentPly === ply - 1) {{
            this.updateEvalBar();
            this.updateCoachCard();
            this.renderBoardArrows();
          }}

          if (ply < this.moves.length) {{
            simChess.move(this.moves[ply]);
          }}
        }}

        this.isAnalyzing = false;
        this.app.engine.setMultiPV(1);
        document.getElementById('review-progress-box').style.display = 'none';
        this.updateAccuracyUI();
        this.updateCoachCard();
        this.renderBoardArrows();
      }}

      classifyMove(idx) {{
        const move = this.moves[idx];
        const before = this.evals[idx];
        const after = this.evals[idx + 1];
        if (!before || !after) return;

        const mover = move.color; // 'w' or 'b'
        const mSign = mover === 'w' ? 1 : -1;

        const winBefore = this.cpToWinPct(before.whiteCp * mSign);
        const winAfter = this.cpToWinPct(after.whiteCp * mSign);
        const winLoss = Math.max(0, winBefore - winAfter);
        const acc = this.calcMoveAccuracy(winBefore, winAfter);

        const playedUci = move.from + move.to + (move.promotion || '');
        const bestUci = before.pv1 ? before.pv1.move : playedUci;
        const bestSan = this.uciToSan(move.before, bestUci);

        // Second-best move gap for Great (!) move detection
        let gapToSecond = 0;
        if (before.pv1 && before.pv2) {{
          const w1 = this.cpToWinPct(before.pv1.whiteCp * mSign);
          const w2 = this.cpToWinPct(before.pv2.whiteCp * mSign);
          gapToSecond = Math.max(0, w1 - w2);
        }}

        // Check Opening Book (first 8 plies)
        const uciLine = this.moves.slice(0, idx + 1).map(m => m.from + m.to + (m.promotion || '')).join(' ');
        const bookName = OPENING_BOOK[uciLine] || null;

        // Check Material Sacrifice for Brilliant (!!)
        const cBefore = new Chess(move.before);
        const cAfter = new Chess(move.after);
        const oppColor = mover === 'w' ? 'b' : 'w';
        const netMatBefore = this.getMaterialScore(cBefore, mover) - this.getMaterialScore(cBefore, oppColor);
        const netMatAfter = this.getMaterialScore(cAfter, mover) - this.getMaterialScore(cAfter, oppColor);
        const gaveUpMaterial = netMatAfter < netMatBefore;
        const isSacrificeTargetAttacked = cAfter.isAttacked(move.to, oppColor) && move.piece !== 'p';

        // Check if opponent gave us a big opportunity on previous move for Miss (✕)
        let prevOppBlundered = false;
        if (idx > 0 && this.evals[idx - 1]) {{
          const prevW = this.cpToWinPct(this.evals[idx - 1].whiteCp * mSign);
          if (winBefore - prevW >= 15) prevOppBlundered = true;
        }}

        let type = 'good';
        if (idx < 8 && bookName && winLoss <= 2.5) {{
          type = 'book';
        }} else if ((gaveUpMaterial || isSacrificeTargetAttacked) && !move.captured && winLoss <= 1.2 && (before.whiteCp * mSign) >= -150 && (after.whiteCp * mSign) >= -50) {{
          type = 'brilliant';
        }} else if ((playedUci === bestUci || winLoss <= 0.3) && gapToSecond >= 12 && !move.captured) {{
          type = 'great';
        }} else if (playedUci === bestUci || winLoss <= 0.5) {{
          type = 'best';
        }} else if (winLoss <= 2.0) {{
          type = 'excellent';
        }} else if (winLoss <= 5.0) {{
          type = 'good';
        }} else if (winLoss <= 10.0) {{
          type = 'inaccuracy';
        }} else if (winLoss <= 20.0) {{
          type = prevOppBlundered ? 'miss' : 'mistake';
        }} else {{
          type = (prevOppBlundered && (after.whiteCp * mSign) >= -80) ? 'miss' : 'blunder';
        }}

        this.moveItems[idx] = {{
          idx,
          move,
          type,
          acc,
          winBefore,
          winAfter,
          winLoss,
          playedUci,
          bestUci,
          bestSan,
          bookName
        }};
      }}

      updateAccuracyUI() {{
        const userScores = [];
        const aiScores = [];
        for (const item of this.moveItems) {{
          if (!item) continue;
          if (item.move.color === this.app.userColor) userScores.push(item.acc);
          else aiScores.push(item.acc);
        }}

        const avg = (arr) => arr.length ? (arr.reduce((a, b) => a + b, 0) / arr.length) : null;
        const uAvg = avg(userScores);
        const aAvg = avg(aiScores);

        document.getElementById('rev-user-acc').textContent = uAvg !== null ? uAvg.toFixed(1) + '%' : '--%';
        document.getElementById('rev-jeevan-acc').textContent = aAvg !== null ? aAvg.toFixed(1) + '%' : '--%';
        document.getElementById('rev-user-elo').textContent = uAvg !== null ? `Est. ${{this.calcEstimatedElo(uAvg)}}` : 'Est. --';
        document.getElementById('rev-jeevan-elo').textContent = aAvg !== null ? `Est. ${{this.calcEstimatedElo(aAvg)}}` : 'Est. --';
      }}

      getActiveLastMove() {{
        if (this.previewLine) {{
          const s = this.previewLine.steps[this.previewLine.stepIdx];
          return s ? {{ from: s.from, to: s.to }} : null;
        }}
        if (this.isRetryMode) return this.retryLastMove || null;
        return this.currentPly > 0 ? this.moves[this.currentPly - 1] : null;
      }}

      getActiveBadge() {{
        if (this.previewLine || this.isRetryMode || this.currentPly === 0) return null;
        const item = this.moveItems[this.currentPly - 1];
        if (!item) return null;
        return {{
          square: item.move.to,
          meta: REVIEW_CLASS_META[item.type]
        }};
      }}

      syncBoardToPly(ply) {{
        this.currentPly = Math.max(0, Math.min(this.moves.length, ply));
        this.isRetryMode = false;
        this.previewLine = null;
        this.showBestOverlay = false;
        const bestBtn = document.getElementById('btn-coach-best');
        if (bestBtn) bestBtn.classList.remove('active');

        this.displayChess.reset();
        for (let i = 0; i < this.currentPly; i++) {{
          this.displayChess.move(this.moves[i]);
        }}

        this.app.selectedSquare = null;
        this.app.legalMovesForSelected = [];
        this.app.updateHintButton();
        this.app.renderBoard();
        this.updateEvalBar();
        this.updateCoachCard();
        this.renderEvalGraph();
        this.renderMoveList();
        this.renderBoardArrows();
        if (this.app.mascot && this.currentPly > 0) {{
          const m = this.moves[this.currentPly - 1];
          const item = this.moveItems[this.currentPly - 1];
          if (m) this.app.mascot.lookAtSquare(m.to, this.app.boardOrientation);
          if (item && m && m.color === this.app.userColor) {{
            this.app.mascot.onReviewMove(item);
          }}
        }}
      }}

      goToPly(ply) {{
        this.stopAutoPlay();
        const target = Math.max(0, Math.min(this.moves.length, ply));
        if (target === this.currentPly && !this.isRetryMode) return;
        const prev = this.currentPly;
        this.syncBoardToPly(target);
        if (target === prev + 1 && this.moves[target - 1]) {{
          if (this.moves[target - 1].captured) sound.capture();
          else sound.move();
        }}
      }}

      toggleAutoPlay() {{
        const btn = document.getElementById('rev-play');
        if (this.autoPlayTimer) {{
          this.stopAutoPlay();
          return;
        }}
        if (this.currentPly >= this.moves.length) {{
          this.syncBoardToPly(0);
        }}
        btn.textContent = '⏸';
        this.autoPlayTimer = setInterval(() => {{
          if (this.currentPly >= this.moves.length) {{
            this.stopAutoPlay();
            return;
          }}
          this.syncBoardToPly(this.currentPly + 1);
          const m = this.moves[this.currentPly - 1];
          if (m) {{ if (m.captured) sound.capture(); else sound.move(); }}
        }}, 850);
      }}

      stopAutoPlay() {{
        if (this.autoPlayTimer) {{
          clearInterval(this.autoPlayTimer);
          this.autoPlayTimer = null;
        }}
        const btn = document.getElementById('rev-play');
        if (btn) btn.textContent = '▶';
      }}

      updateEvalBar() {{
        const ev = this.evals[this.currentPly];
        const fill = document.getElementById('eval-bar-fill');
        const label = document.getElementById('eval-bar-label');
        if (!fill || !label) return;

        const whiteWin = ev ? this.cpToWinPct(ev.whiteCp) : 50;
        const whiteAtBottom = this.app.boardOrientation === 'w';

        fill.className = 'eval-bar-fill ' + (whiteAtBottom ? 'from-bottom' : 'from-top');
        fill.style.height = whiteWin.toFixed(1) + '%';

        const whiteAhead = (ev ? ev.whiteCp : 0) >= 0;
        label.textContent = this.formatEval(ev);
        if (whiteAtBottom) {{
          label.className = 'eval-bar-label ' + (whiteAhead ? 'bottom' : 'top');
        }} else {{
          label.className = 'eval-bar-label ' + (whiteAhead ? 'flipped-top' : 'flipped-bottom');
        }}
      }}

      renderBoardArrows() {{
        const svg = document.getElementById('board-arrow-svg');
        if (!svg) return;
        svg.innerHTML = '';
        if (!this.isActive || this.currentPly === 0 || this.isRetryMode) return;

        const ranks = this.app.boardOrientation === 'w' ? ['8','7','6','5','4','3','2','1'] : ['1','2','3','4','5','6','7','8'];
        const files = this.app.boardOrientation === 'w' ? ['a','b','c','d','e','f','g','h'] : ['h','g','f','e','d','c','b','a'];
        const centerOf = (sq) => ({{
          x: files.indexOf(sq[0]) * 100 + 50,
          y: ranks.indexOf(sq[1]) * 100 + 50
        }});

        if (this.previewLine) {{
          const s = this.previewLine.steps[this.previewLine.stepIdx];
          if (!s) return;
          const p1 = centerOf(s.from);
          const p2 = centerOf(s.to);
          const angle = Math.atan2(p2.y - p1.y, p2.x - p1.x);
          const endX = p2.x - Math.cos(angle) * 22;
          const endY = p2.y - Math.sin(angle) * 22;
          svg.innerHTML = `
            <defs>
              <marker id="arrowPreview" markerWidth="4" markerHeight="4" refX="2.5" refY="2" orient="auto">
                <polygon points="0 0, 4 2, 0 4" fill="#5b9bd5" />
              </marker>
            </defs>
            <line x1="${{p1.x}}" y1="${{p1.y}}" x2="${{endX}}" y2="${{endY}}"
                  stroke="rgba(91, 155, 213, 0.9)" stroke-width="15" stroke-linecap="round"
                  marker-end="url(#arrowPreview)" />
          `;
          return;
        }}

        const item = this.moveItems[this.currentPly - 1];
        if (!item) return;

        const shouldShowBest = this.showBestOverlay || ['inaccuracy', 'mistake', 'miss', 'blunder'].includes(item.type);
        if (!shouldShowBest || !item.bestUci || item.bestUci === item.playedUci) return;

        const p1 = centerOf(item.bestUci.slice(0, 2));
        const p2 = centerOf(item.bestUci.slice(2, 4));
        const angle = Math.atan2(p2.y - p1.y, p2.x - p1.x);
        const endX = p2.x - Math.cos(angle) * 22;
        const endY = p2.y - Math.sin(angle) * 22;

        svg.innerHTML = `
          <defs>
            <marker id="arrowGold" markerWidth="4" markerHeight="4" refX="2.5" refY="2" orient="auto">
              <polygon points="0 0, 4 2, 0 4" fill="#d4af72" />
            </marker>
          </defs>
          <line x1="${{p1.x}}" y1="${{p1.y}}" x2="${{endX}}" y2="${{endY}}"
                stroke="rgba(212, 175, 114, 0.88)" stroke-width="15" stroke-linecap="round"
                marker-end="url(#arrowGold)" />
        `;
      }}

      buildPvSteps(startFen, pvUciMoves, maxSteps = 6) {{
        if (!startFen || !Array.isArray(pvUciMoves) || !pvUciMoves.length) return [];
        const steps = [];
        try {{
          const tmp = new Chess(startFen);
          const limit = Math.min(maxSteps, pvUciMoves.length);
          for (let i = 0; i < limit; i++) {{
            const uci = pvUciMoves[i];
            if (!uci || uci.length < 4) break;
            const moveNum = tmp.moveNumber();
            const color = tmp.turn();
            const res = tmp.move({{
              from: uci.slice(0, 2),
              to: uci.slice(2, 4),
              promotion: uci.length > 4 ? uci[4] : undefined
            }});
            if (!res) break;
            steps.push({{
              san: res.san,
              from: res.from,
              to: res.to,
              captured: !!res.captured,
              color,
              moveNum,
              fenAfter: tmp.fen()
            }});
          }}
        }} catch(e) {{}}
        return steps;
      }}

      previewCalcStep(key, steps, stepIdx) {{
        if (!steps || stepIdx < 0 || stepIdx >= steps.length) return;
        this.stopAutoPlay();
        this.previewLine = {{ key, steps, stepIdx }};
        const target = steps[stepIdx];
        this.displayChess.load(target.fenAfter);
        this.app.selectedSquare = null;
        this.app.legalMovesForSelected = [];
        if (target.captured) sound.capture(); else sound.move();
        this.app.renderBoard();
        this.renderBoardArrows();
        this.updateCoachCard();
      }}

      exitPreviewLine() {{
        if (!this.previewLine) return;
        this.syncBoardToPly(this.currentPly);
      }}

      describeUpcomingTrend(whiteCp, moverColor, evalStr, isMate, mateIn) {{
        const mSign = moverColor === 'w' ? 1 : -1;
        const mCp = whiteCp * mSign;
        if (isMate) {{
          if (mateIn === 0) return 'Delivers immediate checkmate!';
          const mMate = mateIn * mSign;
          return mMate > 0
            ? `Creates a forced checkmate in ${{Math.abs(mMate)}} moves (${{evalStr}}).`
            : `Allows the opponent a forced checkmate in ${{Math.abs(mMate)}} moves (${{evalStr}}).`;
        }}
        if (mCp >= 350) return `Gives a decisive winning advantage (${{evalStr}}) going forward.`;
        if (mCp >= 130) return `Builds a clear advantage (${{evalStr}}) with strong upcoming pressure.`;
        if (mCp >= 45)  return `Secures a slight edge (${{evalStr}}) for the upcoming middlegame/endgame.`;
        if (mCp >= -45) return `Keeps the upcoming game balanced (${{evalStr}}).`;
        if (mCp >= -150) return `Leaves the opponent slightly better (${{evalStr}}) in the upcoming play.`;
        if (mCp >= -350) return `Puts your side under serious pressure (${{evalStr}}) in the next phase.`;
        return `Leaves a tough, losing position (${{evalStr}}) ahead.`;
      }}

      describeImmediateIdea(move) {{
        const names = {{ p: 'pawn', n: 'knight', b: 'bishop', r: 'rook', q: 'queen', k: 'king' }};
        const parts = [];
        if (move.flags && move.flags.includes('k')) parts.push('castles kingside for king safety and rook activation');
        else if (move.flags && move.flags.includes('q')) parts.push('castles queenside and activates the rook');
        if (move.captured) parts.push(`captures a ${{names[move.captured] || 'piece'}} on ${{move.to}}`);
        if (move.promotion) parts.push(`promotes a pawn into a ${{names[move.promotion] || 'queen'}}`);
        if (move.san && move.san.includes('#')) parts.push('delivers checkmate');
        else if (move.san && move.san.includes('+')) parts.push('gives check, forcing an immediate response');
        if (!parts.length) {{
          if (['d4','e4','d5','e5','c4','c5'].includes(move.to) && move.piece === 'p') {{
            parts.push(`claims central space on ${{move.to}}`);
          }} else if (['n','b'].includes(move.piece)) {{
            parts.push(`develops/repositions the ${{names[move.piece]}} to ${{move.to}}`);
          }} else {{
            parts.push(`places the ${{names[move.piece]}} on ${{move.to}}`);
          }}
        }}
        return parts.join(' and ');
      }}

      buildMoveExplanation(item, before, after, upcomingSteps, bestSteps, altSteps) {{
        const who = item.move.color === this.app.userColor ? 'You' : 'Jeevan';
        const mSign = item.move.color === 'w' ? 1 : -1;
        const evalBeforeStr = this.formatEval(before);
        const evalAfterStr = this.formatEval(after);
        const idea = this.describeImmediateIdea(item.move);
        const trend = this.describeUpcomingTrend(after.whiteCp, item.move.color, evalAfterStr, after.isMate, after.mateIn);
        const nextReply = upcomingSteps.length ? ` Expected follow-up: ${{upcomingSteps.slice(0, 3).map(s => s.san).join(' ')}}.` : '';

        if (item.type === 'book') {{
          const name = item.bookName ? `${{item.bookName}}: ` : '';
          return `${{name}}${{item.move.san}} ${{idea}}. ${{trend}}${{nextReply}}`;
        }}
        if (item.type === 'brilliant') {{
          return `Brilliant sacrifice! ${{item.move.san}} ${{idea}} — even though material is offered, calculations show full tactical compensation. ${{trend}}${{nextReply}}`;
        }}
        if (item.type === 'great') {{
          const alt2 = before && before.pv2 ? before.pv2 : null;
          const alt2San = alt2 ? this.uciToSan(item.move.before, alt2.move) : '';
          const alt2Eval = alt2 ? this.formatEval({{ whiteCp: alt2.whiteCp, isMate: alt2.isMate, mateIn: alt2.mateIn ? alt2.mateIn * mSign : null }}) : '';
          const whyOnly = alt2San ? ` It was the ONLY move holding ${{evalAfterStr}} — the 2nd-best option (${{alt2San}}) drops to ${{alt2Eval}}.` : '';
          return `${{who}} ${{idea}}.${{whyOnly}} ${{trend}}`;
        }}
        if (item.type === 'best') {{
          return `Top choice: ${{item.move.san}} ${{idea}}. ${{trend}}${{nextReply}}`;
        }}
        if (item.type === 'excellent' || item.type === 'good') {{
          const pref = (item.bestUci !== item.playedUci && item.bestSan) ? ` (${{item.bestSan}} was slightly sharper.)` : '';
          return `${{item.move.san}} ${{idea}}. ${{trend}}${{pref}}`;
        }}

        // Inaccuracy / Mistake / Miss / Blunder
        const refutation = upcomingSteps.length ? ` The opponent can continue with ${{upcomingSteps.slice(0, 3).map(s => s.san).join(' ')}}.` : '';
        const bestAlt = item.bestSan ? ` Playing ${{item.bestSan}} instead kept ${{evalBeforeStr}}.` : '';
        return `${{item.move.san}} ${{idea}}, shifting evaluation from ${{evalBeforeStr}} to ${{evalAfterStr}}.${{refutation}}${{bestAlt}} ${{trend}}`;
      }}

      renderCalcBox(item, before, after) {{
        const box = document.getElementById('coach-calc-box');
        if (!box) return;
        box.innerHTML = '';

        const upcomingSteps = (after && after.pv1 && after.pv1.pv) ? this.buildPvSteps(item.move.after, after.pv1.pv, 6) : [];
        const bestSteps = (before && before.pv1 && before.pv1.pv && item.bestUci !== item.playedUci)
          ? this.buildPvSteps(item.move.before, before.pv1.pv, 6) : [];
        const alt2Steps = (item.type === 'great' && before && before.pv2 && before.pv2.pv)
          ? this.buildPvSteps(item.move.before, before.pv2.pv, 5) : [];

        const lines = [];
        if (upcomingSteps.length) {{
          lines.push({{
            key: 'upcoming',
            label: 'Upcoming Calculation',
            evalText: this.formatEval(after),
            steps: upcomingSteps
          }});
        }}
        if (bestSteps.length) {{
          lines.push({{
            key: 'best',
            label: `Best Line (${{item.bestSan}})`,
            evalText: this.formatEval(before),
            steps: bestSteps
          }});
        }}
        if (alt2Steps.length) {{
          const mSign = item.move.color === 'w' ? 1 : -1;
          const pv2 = before.pv2;
          lines.push({{
            key: 'alt2',
            label: `Why 2nd-Best Fails`,
            evalText: this.formatEval({{ whiteCp: pv2.whiteCp, isMate: pv2.isMate, mateIn: pv2.mateIn ? pv2.mateIn * mSign : null }}),
            steps: alt2Steps
          }});
        }}

        if (!lines.length) {{
          box.classList.remove('active');
          return;
        }}

        box.classList.add('active');
        lines.forEach(line => {{
          const group = document.createElement('div');
          group.className = 'calc-line-group';

          const hdr = document.createElement('div');
          hdr.className = 'calc-line-header';
          hdr.innerHTML = `<span>${{line.label}}</span><span class="calc-eval-pill">${{line.evalText}}</span>`;
          group.appendChild(hdr);

          const chips = document.createElement('div');
          chips.className = 'calc-chips';
          line.steps.forEach((st, sIdx) => {{
            if (st.color === 'w' || sIdx === 0) {{
              const mNum = document.createElement('span');
              mNum.className = 'calc-mnum';
              mNum.textContent = st.color === 'w' ? `${{st.moveNum}}.` : `${{st.moveNum}}...`;
              chips.appendChild(mNum);
            }}
            const btn = document.createElement('button');
            btn.className = 'calc-chip';
            if (this.previewLine && this.previewLine.key === line.key && this.previewLine.stepIdx === sIdx) {{
              btn.classList.add('active');
            }}
            btn.textContent = st.san;
            btn.title = 'Click to view this calculated board position';
            btn.addEventListener('click', () => this.previewCalcStep(line.key, line.steps, sIdx));
            chips.appendChild(btn);
          }});
          group.appendChild(chips);
          box.appendChild(group);
        }});

        if (this.previewLine) {{
          const bar = document.createElement('div');
          bar.className = 'calc-preview-bar';
          bar.innerHTML = `<span>Previewing step ${{this.previewLine.stepIdx + 1}}/${{this.previewLine.steps.length}}</span>`;
          const controls = document.createElement('div');
          controls.style.display = 'flex';
          controls.style.gap = '4px';

          const prevBtn = document.createElement('button');
          prevBtn.className = 'btn-coach';
          prevBtn.textContent = '◀';
          prevBtn.disabled = this.previewLine.stepIdx <= 0;
          prevBtn.addEventListener('click', () => this.previewCalcStep(this.previewLine.key, this.previewLine.steps, this.previewLine.stepIdx - 1));

          const nextBtn = document.createElement('button');
          nextBtn.className = 'btn-coach';
          nextBtn.textContent = '▶';
          nextBtn.disabled = this.previewLine.stepIdx >= this.previewLine.steps.length - 1;
          nextBtn.addEventListener('click', () => this.previewCalcStep(this.previewLine.key, this.previewLine.steps, this.previewLine.stepIdx + 1));

          const resetBtn = document.createElement('button');
          resetBtn.className = 'btn-coach';
          resetBtn.textContent = 'Back to Move';
          resetBtn.addEventListener('click', () => this.exitPreviewLine());

          controls.appendChild(prevBtn);
          controls.appendChild(nextBtn);
          controls.appendChild(resetBtn);
          bar.appendChild(controls);
          box.appendChild(bar);
        }}
      }}

      updateCoachCard() {{
        const card = document.getElementById('review-coach-card');
        const badge = document.getElementById('coach-badge');
        const title = document.getElementById('coach-title');
        const desc = document.getElementById('coach-desc');
        const calcBox = document.getElementById('coach-calc-box');
        const btnBest = document.getElementById('btn-coach-best');
        const btnRetry = document.getElementById('btn-coach-retry');
        const btnNextM = document.getElementById('btn-coach-next-mistake');

        const hasSuboptimal = this.moveItems.some(it => it && ['inaccuracy', 'mistake', 'miss', 'blunder'].includes(it.type));
        btnNextM.style.display = hasSuboptimal ? 'inline-block' : 'none';

        if (this.isRetryMode) {{
          badge.className = 'coach-badge cls-great';
          badge.textContent = '↻';
          title.textContent = 'Retry Move Mode';
          desc.textContent = this.retryResultText || 'Play a better move on the board to test your idea!';
          if (calcBox) {{ calcBox.innerHTML = ''; calcBox.classList.remove('active'); }}
          btnBest.style.display = 'none';
          btnRetry.style.display = 'inline-block';
          btnRetry.textContent = 'Back to Review';
          card.style.borderLeftColor = '#5b9bd5';
          return;
        }}

        btnRetry.textContent = 'Retry Move';

        if (this.currentPly === 0) {{
          badge.className = 'coach-badge cls-book';
          badge.textContent = '♔';
          title.textContent = 'Starting Position';
          desc.textContent = 'Use the arrows or move list to review every move, its upcoming impact, and calculated variations.';
          if (calcBox) {{ calcBox.innerHTML = ''; calcBox.classList.remove('active'); }}
          btnBest.style.display = 'none';
          btnRetry.style.display = 'none';
          card.style.borderLeftColor = '#c89f68';
          return;
        }}

        const item = this.moveItems[this.currentPly - 1];
        if (!item) {{
          badge.className = 'coach-badge cls-good';
          badge.textContent = '…';
          title.textContent = `${{this.moves[this.currentPly - 1].san}}`;
          desc.textContent = 'Calculating continuation lines...';
          if (calcBox) {{ calcBox.innerHTML = ''; calcBox.classList.remove('active'); }}
          btnBest.style.display = 'none';
          btnRetry.style.display = 'none';
          return;
        }}

        const before = this.evals[this.currentPly - 1];
        const after = this.evals[this.currentPly];
        const meta = REVIEW_CLASS_META[item.type];
        badge.className = `coach-badge ${{meta.cls}}`;
        badge.textContent = meta.icon;
        card.style.borderLeftColor = meta.color;

        const upcomingSteps = (after && after.pv1 && after.pv1.pv) ? this.buildPvSteps(item.move.after, after.pv1.pv, 6) : [];
        const bestSteps = (before && before.pv1 && before.pv1.pv) ? this.buildPvSteps(item.move.before, before.pv1.pv, 6) : [];
        const altSteps = (before && before.pv2 && before.pv2.pv) ? this.buildPvSteps(item.move.before, before.pv2.pv, 5) : [];

        const article = ['inaccuracy', 'excellent'].includes(item.type) ? 'an' : 'a';
        if (item.type === 'brilliant') title.textContent = `${{item.move.san}} is Brilliant!`;
        else if (item.type === 'best') title.textContent = `${{item.move.san}} is the Best move`;
        else title.textContent = `${{item.move.san}} is ${{article}} ${{meta.label}} move`;

        desc.textContent = this.buildMoveExplanation(item, before, after, upcomingSteps, bestSteps, altSteps);
        this.renderCalcBox(item, before, after);

        const isSuboptimal = ['inaccuracy', 'mistake', 'miss', 'blunder'].includes(item.type);
        btnBest.style.display = (item.bestUci !== item.playedUci) ? 'inline-block' : 'none';
        btnRetry.style.display = (isSuboptimal && item.move.color === this.app.userColor) ? 'inline-block' : 'none';
      }}

      toggleRetryMode() {{
        if (this.isRetryMode) {{
          this.syncBoardToPly(this.currentPly);
          return;
        }}
        if (this.currentPly === 0) return;
        this.stopAutoPlay();
        this.isRetryMode = true;
        this.retryLastMove = null;
        this.retryResultText = 'Make your alternative move on the board!';
        const item = this.moveItems[this.currentPly - 1];
        this.retryColor = item ? item.move.color : this.app.userColor;

        // Rewind displayChess 1 ply so user can play from before the mistake
        this.displayChess.reset();
        for (let i = 0; i < this.currentPly - 1; i++) {{
          this.displayChess.move(this.moves[i]);
        }}
        this.app.selectedSquare = null;
        this.app.legalMovesForSelected = [];
        this.app.updateHintButton();
        this.app.renderBoard();
        this.renderBoardArrows();
        this.updateCoachCard();
      }}

      async handleRetryMove(from, to, promotion = 'q') {{
        if (!this.isRetryMode || this.isCheckingRetry) return;
        const moveRes = this.displayChess.move({{ from, to, promotion }});
        if (!moveRes) return;

        this.retryLastMove = moveRes;
        this.app.selectedSquare = null;
        this.app.legalMovesForSelected = [];
        if (moveRes.captured) sound.capture(); else sound.move();
        this.app.renderBoard();

        const idx = this.currentPly - 1;
        const item = this.moveItems[idx];
        const playedUci = moveRes.from + moveRes.to + (moveRes.promotion || '');

        this.isCheckingRetry = true;
        this.retryResultText = `Evaluating ${{moveRes.san}}...`;
        this.updateCoachCard();

        const uciLine = this.moves.slice(0, idx).map(m => m.from + m.to + (m.promotion || ''));
        uciLine.push(playedUci);
        const res = await this.app.engine.analyzePosition(uciLine, 60);
        this.isCheckingRetry = false;

        if (!this.isRetryMode) return;
        if (res && res.pv1 && item) {{
          const mSign = moveRes.color === 'w' ? 1 : -1;
          const oppTurn = this.displayChess.turn();
          const newWhiteCp = res.pv1.cp * (oppTurn === 'w' ? 1 : -1);
          const winNew = this.cpToWinPct(newWhiteCp * mSign);
          const winDrop = Math.max(0, item.winBefore - winNew);
          if (playedUci === item.bestUci || winDrop <= 1.2) {{
            this.retryResultText = `Great find! ${{moveRes.san}} is strong (${{((newWhiteCp) / 100).toFixed(1)}}). Click "Back to Review" to continue.`;
          }} else {{
            this.retryResultText = `${{moveRes.san}} still loses some edge (Best was ${{item.bestSan}}). Try another move or click "Back to Review".`;
          }}
        }} else {{
          this.retryResultText = `Played ${{moveRes.san}}. Click "Back to Review" to continue.`;
        }}
        this.updateCoachCard();
      }}

      jumpToNextMistake() {{
        const targetTypes = ['inaccuracy', 'mistake', 'miss', 'blunder'];
        for (let i = this.currentPly; i < this.moveItems.length; i++) {{
          const it = this.moveItems[i];
          if (it && it.move.color === this.app.userColor && targetTypes.includes(it.type)) {{
            this.goToPly(i + 1);
            return;
          }}
        }}
        // Wrap around from beginning
        for (let i = 0; i < this.currentPly; i++) {{
          const it = this.moveItems[i];
          if (it && it.move.color === this.app.userColor && targetTypes.includes(it.type)) {{
            this.goToPly(i + 1);
            return;
          }}
        }}
        showToast("No mistakes found for your side!");
      }}

      renderEvalGraph() {{
        const svg = document.getElementById('review-eval-graph');
        if (!svg) return;
        const W = 300, H = 76, mid = H / 2;
        const n = Math.max(1, this.moves.length);

        const pts = [];
        for (let i = 0; i <= this.moves.length; i++) {{
          const ev = this.evals[i];
          const winPct = ev ? this.cpToWinPct(ev.whiteCp) : 50;
          const x = (i / n) * W;
          const y = H - (winPct / 100) * H;
          pts.push({{ x, y, i }});
        }}

        let areaD = `M 0 ${{mid}} `;
        pts.forEach(p => {{ areaD += `L ${{p.x.toFixed(1)}} ${{p.y.toFixed(1)}} `; }});
        areaD += `L ${{W}} ${{mid}} Z`;

        let lineD = '';
        pts.forEach((p, k) => {{ lineD += (k === 0 ? 'M ' : 'L ') + `${{p.x.toFixed(1)}} ${{p.y.toFixed(1)}} `; }});

        const curX = ((this.currentPly / n) * W).toFixed(1);
        const curY = pts[this.currentPly] ? pts[this.currentPly].y.toFixed(1) : mid;

        let dotsHtml = '';
        for (let i = 0; i < this.moveItems.length; i++) {{
          const it = this.moveItems[i];
          if (!it || !['brilliant', 'great', 'mistake', 'miss', 'blunder'].includes(it.type)) continue;
          const pt = pts[i + 1];
          if (!pt) continue;
          dotsHtml += `<circle cx="${{pt.x.toFixed(1)}}" cy="${{pt.y.toFixed(1)}}" r="2.7" fill="${{REVIEW_CLASS_META[it.type].color}}" />`;
        }}

        svg.innerHTML = `
          <rect x="0" y="0" width="${{W}}" height="${{H}}" fill="#211e1b" rx="4"/>
          <line x1="0" y1="${{mid}}" x2="${{W}}" y2="${{mid}}" stroke="rgba(255,255,255,0.16)" stroke-dasharray="3 3" stroke-width="1"/>
          <path d="${{areaD}}" fill="rgba(240, 217, 181, 0.32)" />
          <path d="${{lineD}}" fill="none" stroke="#dfc08d" stroke-width="1.6" />
          ${{dotsHtml}}
          <line x1="${{curX}}" y1="0" x2="${{curX}}" y2="${{H}}" stroke="#f4efe8" stroke-width="1.3" opacity="0.7" />
          <circle cx="${{curX}}" cy="${{curY}}" r="3.8" fill="#f4efe8" stroke="#161412" stroke-width="1.2" />
        `;
      }}

      renderMoveList() {{
        const box = document.getElementById('review-move-list');
        if (!box) return;
        box.innerHTML = '';

        let row = null;
        for (let i = 0; i < this.moves.length; i++) {{
          if (i % 2 === 0) {{
            row = document.createElement('div');
            row.className = 'move-row';
            const num = document.createElement('span');
            num.className = 'move-num';
            num.textContent = `${{Math.floor(i / 2) + 1}}.`;
            row.appendChild(num);
            box.appendChild(row);
          }}

          const span = document.createElement('span');
          span.className = 'rev-move-san' + (this.currentPly === i + 1 ? ' active' : '');
          const item = this.moveItems[i];
          let badgeHtml = '';
          if (item) {{
            const meta = REVIEW_CLASS_META[item.type];
            badgeHtml = `<span class="rev-mini-badge ${{meta.cls}}">${{meta.icon}}</span>`;
          }}
          span.innerHTML = `<span>${{this.moves[i].san}}</span>${{badgeHtml}}`;
          span.addEventListener('click', () => this.goToPly(i + 1));
          row.appendChild(span);
        }}

        const activeEl = box.querySelector('.rev-move-san.active');
        if (activeEl) activeEl.scrollIntoView({{ block: 'nearest' }});
      }}

      renderBreakdown() {{
        const container = document.getElementById('review-breakdown-list');
        if (!container) return;

        const order = ['brilliant', 'great', 'best', 'excellent', 'good', 'book', 'inaccuracy', 'mistake', 'miss', 'blunder'];
        const counts = {{}};
        order.forEach(k => counts[k] = {{ u: 0, a: 0 }});

        for (const item of this.moveItems) {{
          if (!item) continue;
          if (item.move.color === this.app.userColor) counts[item.type].u++;
          else counts[item.type].a++;
        }}

        let html = `
          <div class="breakdown-row" style="color: var(--text-muted); font-weight: 700; border-bottom: 1px solid var(--border-subtle); padding-bottom: 4px; margin-bottom: 2px;">
            <span></span><span>Classification</span><span style="text-align:center;">You</span><span style="text-align:center;">Bot</span>
          </div>
        `;
        order.forEach(k => {{
          const m = REVIEW_CLASS_META[k];
          html += `
            <div class="breakdown-row">
              <span class="rev-mini-badge ${{m.cls}}" style="text-align:center;">${{m.icon}}</span>
              <span style="color: ${{m.color}}; font-weight: 600;">${{m.label}}</span>
              <span class="breakdown-count">${{counts[k].u}}</span>
              <span class="breakdown-count">${{counts[k].a}}</span>
            </div>
          `;
        }});
        container.innerHTML = html;
      }}

      exit() {{
        if (!this.isActive && !this.isAnalyzing) return;
        this.cancelFlag = true;
        this.isActive = false;
        this.isAnalyzing = false;
        this.isRetryMode = false;
        this.stopAutoPlay();
        this.app.engine.cancelAnalysis();
        this.app.engine.setMultiPV(1);

        document.getElementById('sidebar-review-panel').classList.remove('active');
        document.getElementById('sidebar-play-panel').style.display = 'flex';
        document.getElementById('eval-bar').classList.remove('active');
        const svg = document.getElementById('board-arrow-svg');
        if (svg) svg.innerHTML = '';

        this.app.selectedSquare = null;
        this.app.legalMovesForSelected = [];
        this.app.updateHintButton();
        this.app.renderBoard();
      }}
    }}

    /**
     * Top Spectator Mascot: Animated Jeevan Kundu watching the board & trash-talking
     */
    class JeevanMascotController {{
      constructor(app) {{
        this.app = app;
        this.banner = document.getElementById('jeevan-mascot-banner');
        this.stage = document.getElementById('mascot-stage');
        this.svg = document.getElementById('jeevan-mascot-svg');
        this.quoteLine = document.getElementById('mascot-quote-line');
        this.quoteEmoji = document.getElementById('mascot-quote-emoji');
        this.quoteText = document.getElementById('mascot-quote');

        this.talkTimer = null;
        this.blinkTimer = null;
        this.idleTimer = null;
        this.lookResetTimer = null;
        this.lastSpokeAt = 0;
        this.lastIdx = {{}};

        this.LINES = {{
          startWhite: [
            {{ emoji: '😏', text: '"Alright challenger, White pieces first. Try not to blunder by move 5!"' }},
            {{ emoji: '🤣', text: '"You think you can defeat Jeevan? Bold opening speech — show me on the board!"' }},
            {{ emoji: '👑', text: '"Eyes locked on every square. Go ahead, push a pawn and pray."' }}
          ],
          startBlack: [
            {{ emoji: '😎', text: '"Playing Black? Let me show you how real chess starts!"' }},
            {{ emoji: '🔥', text: '"Hope your opening prep isn\\'t from a 100 Elo TikTok tutorial 🤣"' }},
            {{ emoji: '👀', text: '"I\\'ll lead with White. Hold onto your king while you still can."' }}
          ],
          userCapture: [
            {{ emoji: '😏', text: '"Oh, you took that? Cute. Let me calculate why you shouldn\\'t have."' }},
            {{ emoji: '👀', text: '"Hope that pawn/piece tasted good — because danger is coming next."' }},
            {{ emoji: '🤨', text: '"Wait... did you actually check if that square was safe?"' }}
          ],
          jeevanCapture: [
            {{ emoji: '🤣', text: '"Yoink! Free delivery straight to my captured tray!"' }},
            {{ emoji: '😎', text: '"Thanks for donating material. Very generous of you!"' }},
            {{ emoji: '💀', text: '"Did you leave that piece undefended on purpose, or is this charity chess?"' }}
          ],
          jeevanCheck: [
            {{ emoji: '😈', text: '"CHECK! Nowhere comfortable left for that nervous little king!"' }},
            {{ emoji: '⚡', text: '"Knock knock — CHECK! Your king is dancing now 🤣"' }},
            {{ emoji: '👑', text: '"Check! Let\\'s see how smoothly you wiggle out of this one."' }}
          ],
          userCheck: [
            {{ emoji: '😳', text: '"Whoa, cheeky check! Okay, calm down, already planned around it."' }},
            {{ emoji: '🤨', text: '"A check? Cute fireworks. Doesn\\'t change the big picture!"' }},
            {{ emoji: '😏', text: '"Nice check — too bad your attack stops right here."' }}
          ],
          userCastle: [
            {{ emoji: '🏰', text: '"Tucking the king away? Smart... too bad I still know your address."' }},
            {{ emoji: '😏', text: '"Nice castle! Just picked which flank I\\'m tearing open next."' }}
          ],
          promo: [
            {{ emoji: '👑', text: '"A new queen on the board?! Time to raise the heat!"' }},
            {{ emoji: '🔥', text: '"Promotion chaos! Every diagonal is locked down now."' }}
          ],
          userBehind: [
            {{ emoji: '🤣', text: '"Down on material already? 100 Elo mode activated!"' }},
            {{ emoji: '💀', text: '"Look at that piece count gap... should I fetch your white flag?"' }},
            {{ emoji: '😏', text: '"Giving away pieces like candy won\\'t win you points with FIDE!"' }}
          ],
          userAhead: [
            {{ emoji: '😳', text: '"Wait a minute... up in material?! Watch yourself, endgame trap incoming!"' }},
            {{ emoji: '😠', text: '"Alright, good tactics. Don\\'t celebrate before checkmate!"' }}
          ],
          userNormal: [
            {{ emoji: '😏', text: '"Interesting move. Probably not the one that saves you, though."' }},
            {{ emoji: '👀', text: '"Hmm... I see what you\\'re trying to cook. Not happening."' }},
            {{ emoji: '🤣', text: '"Wait — THAT was your big masterplan? Let\\'s punish it."' }},
            {{ emoji: '👑', text: '"Not bad, not scary either. My turn."' }},
            {{ emoji: '🧐', text: '"Playing that square, huh? Bold confidence for someone down on prep."' }}
          ],
          jeevanNormal: [
            {{ emoji: '😎', text: '"Clean, clinical, ruthless. Your turn — try keeping up!"' }},
            {{ emoji: '🔥', text: '"Every piece improving. Feel the pressure creeping in?"' }},
            {{ emoji: '😏', text: '"Found something nasty there. Let\\'s see if you spot the threat!"' }}
          ],
          thinking: [
            {{ emoji: '🧐', text: '"Scanning every variation... deciding which way hurts more."' }},
            {{ emoji: '💭', text: '"Hold on... calculating three ways to crack your fortress."' }},
            {{ emoji: '🎯', text: '"Locking in on your weakest square right now..."' }}
          ],
          hintUsed: [
            {{ emoji: '🤣', text: '"Calling for a Hint?! Thought you could handle Jeevan solo!"' }},
            {{ emoji: '👀', text: '"Aha! Needed a lifeline there, huh? Don\\'t worry, I won\\'t tell anyone!"' }},
            {{ emoji: '😏', text: '"Using up your 4 hints already? Burn them wisely — won\\'t save your king!"' }}
          ],
          undoUsed: [
            {{ emoji: '😂', text: '"Takeback button getting a workout today! Pretend I didn\\'t see that move."' }},
            {{ emoji: '🤣', text: '"Rewinding time?! Haha, fine, take another shot — same ending though!"' }}
          ],
          idle: [
            {{ emoji: '⏳', text: '"Hello? Still there or staring at the screen hoping pieces move themselves? 🤣"' }},
            {{ emoji: '👀', text: '"Clock is ticking, Grandmaster! Don\\'t freeze now!"' }},
            {{ emoji: '😏', text: '"Calculating for 15 seconds won\\'t hide that weakness on your kingside!"' }}
          ],
          winJeevan: [
            {{ emoji: '🤣', text: '"HAHA! Khelna sikh le 100 elo ke bot 🤣 Better luck next lifetime!"' }},
            {{ emoji: '👑', text: '"Checkmate! Crown stays right where it belongs!"' }}
          ],
          winTimeout: [
            {{ emoji: '⏱️', text: '"Out of time! Fast mind AND sharp chess needed to beat Jeevan Kundu 🤣"' }}
          ],
          winUser: [
            {{ emoji: '👏', text: '"Wait... you actually beat me?! Respect! Run it back right now — no mercy next time!"' }}
          ],
          draw: [
            {{ emoji: '🤝', text: '"A draw?! Barely slipped off the hook! Ready for a tiebreaker?"' }}
          ],
          reviewStart: [
            {{ emoji: '🔍', text: '"Welcome to Game Review! Let\\'s expose every single slip-up on the board 😏"' }}
          ],
          reviewMistake: [
            {{ emoji: '🤣', text: '"Oof! Look at that swing — my eyebrows just hit the ceiling on that blunder!"' }},
            {{ emoji: '💀', text: '"Right there! That\\'s the exact moment things went downhill fast!"' }}
          ],
          reviewGood: [
            {{ emoji: '👏', text: '"Okay, credit where due — that was actually a clean find!"' }},
            {{ emoji: '😳', text: '"Hold on, that calculation was sharp! Respect."' }}
          ],
          manualRoast: [
            {{ emoji: '🤣', text: '"Clicking my face won\\'t make your knight fork disappear! Play chess!"' }},
            {{ emoji: '😎', text: '"100 Elo energy spotted. Prove me wrong with a real move!"' }},
            {{ emoji: '👑', text: '"Yes, I see ALL 64 squares. Yes, I spotted that hanging pawn."' }},
            {{ emoji: '🔥', text: '"Less poking the mascot, more defending your king!"' }}
          ]
        }};

        this.init();
      }}

      init() {{
        if (!this.banner) return;
        this.bindTracking();
        this.scheduleBlink();

        const triggerManual = () => {{
          this.sayFrom('manualRoast', 'roast', true);
          this.glanceCenter();
        }};
        if (this.stage) this.stage.addEventListener('click', triggerManual);
      }}

      bindTracking() {{
        const screen = document.getElementById('game-screen');
        if (!screen) return;

        screen.addEventListener('pointermove', (e) => {{
          if (!this.svg || !this.app || this.app.engine.isThinking) return;
          const rect = this.svg.getBoundingClientRect();
          if (!rect.width) return;
          const cx = rect.left + rect.width / 2;
          const cy = rect.top + rect.height / 2;
          const dx = e.clientX - cx;
          const dy = e.clientY - cy;
          const lookX = Math.max(-3.0, Math.min(3.0, dx / 135));
          const lookY = Math.max(-1.6, Math.min(2.6, dy / 145 + 0.7));
          this.setPupils(lookX, lookY);
        }});
      }}

      setPupils(x, y) {{
        if (!this.svg) return;
        this.svg.style.setProperty('--look-x', x.toFixed(2) + 'px');
        this.svg.style.setProperty('--look-y', y.toFixed(2) + 'px');
      }}

      glanceCenter() {{
        this.setPupils(0, 1.5);
      }}

      lookAtSquare(sq, orientation = 'w') {{
        if (!sq || sq.length < 2) return;
        const fileIdx = 'abcdefgh'.indexOf(sq[0]);
        const rankNum = parseInt(sq[1], 10);
        if (fileIdx < 0 || isNaN(rankNum)) return;

        const normX = orientation === 'w' ? (fileIdx - 3.5) / 3.5 : (3.5 - fileIdx) / 3.5;
        const rankRow = orientation === 'w' ? (8 - rankNum) : (rankNum - 1);
        const normY = (rankRow / 7); // 0 top, 1 bottom

        const px = Math.max(-3.1, Math.min(3.1, normX * 2.7 - 0.5));
        const py = 0.6 + normY * 2.0; // looking downward across board ranks
        this.setPupils(px, py);
      }}

      scheduleBlink() {{
        if (this.blinkTimer) clearTimeout(this.blinkTimer);
        const delay = 2800 + Math.floor(Math.random() * 2600);
        this.blinkTimer = setTimeout(() => {{
          if (this.banner) {{
            this.banner.classList.add('is-blinking');
            setTimeout(() => {{
              if (this.banner) this.banner.classList.remove('is-blinking');
            }}, 140);
          }}
          this.scheduleBlink();
        }}, delay);
      }}

      resetIdleTimer() {{
        if (this.idleTimer) clearTimeout(this.idleTimer);
        if (!this.app || this.app.isGameOver || (this.app.review && this.app.review.isActive)) return;
        if (this.app.chess.turn() !== this.app.userColor) return;

        this.idleTimer = setTimeout(() => {{
          if (!this.app || this.app.isGameOver || (this.app.review && this.app.review.isActive)) return;
          if (this.app.chess.turn() === this.app.userColor && !this.app.engine.isThinking) {{
            this.sayFrom('idle', 'roast', true);
          }}
        }}, 13500);
      }}

      stopIdleTimer() {{
        if (this.idleTimer) {{
          clearTimeout(this.idleTimer);
          this.idleTimer = null;
        }}
      }}

      setMood(mood) {{
        if (!this.banner) return;
        this.banner.setAttribute('data-mood', mood || 'roast');
      }}

      pick(category) {{
        const pool = this.LINES[category] || this.LINES.userNormal;
        let idx = Math.floor(Math.random() * pool.length);
        if (pool.length > 1 && idx === this.lastIdx[category]) {{
          idx = (idx + 1) % pool.length;
        }}
        this.lastIdx[category] = idx;
        return pool[idx];
      }}

      sayFrom(category, mood = 'roast', force = false) {{
        const item = this.pick(category);
        this.say(item.text, mood, item.emoji, force);
      }}

      say(text, mood = 'roast', emoji = '😏', force = false) {{
        if (!this.banner || !this.quoteText) return;
        const now = Date.now();
        if (!force && now - this.lastSpokeAt < 1200) {{
          this.setMood(mood);
          return;
        }}
        this.lastSpokeAt = now;
        this.setMood(mood);

        if (this.quoteEmoji) this.quoteEmoji.textContent = emoji;
        this.quoteText.textContent = text;

        if (this.quoteLine) {{
          this.quoteLine.classList.remove('pop');
          void this.quoteLine.offsetWidth;
          this.quoteLine.classList.add('pop');
        }}

        this.banner.classList.add('is-talking');
        if (this.talkTimer) clearTimeout(this.talkTimer);
        this.talkTimer = setTimeout(() => {{
          if (this.banner) this.banner.classList.remove('is-talking');
        }}, 850);
      }}

      getMaterialDiffForUser(chessInst) {{
        const vals = {{ p: 1, n: 3, b: 3, r: 5, q: 9, k: 0 }};
        let uPts = 0, oPts = 0;
        const b = chessInst.board();
        for (let r = 0; r < 8; r++) {{
          for (let f = 0; f < 8; f++) {{
            const sq = b[r][f];
            if (sq) {{
              if (sq.color === this.app.userColor) uPts += vals[sq.type] || 0;
              else oPts += vals[sq.type] || 0;
            }}
          }}
        }}
        return uPts - oPts;
      }}

      onGameStart(userColor) {{
        this.glanceCenter();
        this.sayFrom(userColor === 'w' ? 'startWhite' : 'startBlack', 'roast', true);
        if (userColor === 'w') this.resetIdleTimer();
        else this.stopIdleTimer();
      }}

      onUserMove(moveRes, chessInst) {{
        this.stopIdleTimer();
        if (moveRes && moveRes.to) this.lookAtSquare(moveRes.to, this.app.boardOrientation);

        const diff = this.getMaterialDiffForUser(chessInst);
        if (chessInst.inCheck()) {{
          this.sayFrom('userCheck', 'shock', true);
        }} else if (moveRes.promotion) {{
          this.sayFrom('promo', 'shock', true);
        }} else if (moveRes.captured) {{
          this.sayFrom('userCapture', 'roast', true);
        }} else if (moveRes.flags && (moveRes.flags.includes('k') || moveRes.flags.includes('q'))) {{
          this.sayFrom('userCastle', 'roast', true);
        }} else if (diff <= -3) {{
          this.sayFrom('userBehind', 'roast', false);
        }} else if (diff >= 3) {{
          this.sayFrom('userAhead', 'shock', false);
        }} else {{
          this.sayFrom('userNormal', 'roast', false);
        }}
      }}

      onBotThinking() {{
        this.stopIdleTimer();
        this.setMood('thinking');
        if (Math.random() < 0.45) {{
          this.sayFrom('thinking', 'thinking', false);
        }}
      }}

      onBotMove(moveRes, chessInst) {{
        if (moveRes && moveRes.to) this.lookAtSquare(moveRes.to, this.app.boardOrientation);
        const diff = this.getMaterialDiffForUser(chessInst);

        if (chessInst.inCheck()) {{
          this.sayFrom('jeevanCheck', 'roast', true);
        }} else if (moveRes.promotion) {{
          this.sayFrom('promo', 'win', true);
        }} else if (moveRes.captured) {{
          this.sayFrom('jeevanCapture', 'roast', true);
        }} else if (diff <= -4) {{
          this.sayFrom('userBehind', 'roast', true);
        }} else {{
          this.sayFrom('jeevanNormal', 'roast', false);
        }}
        this.resetIdleTimer();
      }}

      onHintUsed(hintsLeft) {{
        this.glanceCenter();
        this.sayFrom('hintUsed', 'roast', true);
      }}

      onUndoUsed() {{
        this.glanceCenter();
        this.sayFrom('undoUsed', 'roast', true);
        this.resetIdleTimer();
      }}

      onGameOver(reason, winner, userColor) {{
        this.stopIdleTimer();
        this.glanceCenter();
        if (winner === userColor) {{
          this.sayFrom('winUser', 'lose', true);
        }} else if (winner !== null) {{
          this.sayFrom(reason === 'timeout' ? 'winTimeout' : 'winJeevan', 'win', true);
        }} else {{
          this.sayFrom('draw', 'roast', true);
        }}
      }}

      onReviewStart() {{
        this.stopIdleTimer();
        this.glanceCenter();
        this.sayFrom('reviewStart', 'roast', true);
      }}

      onReviewMove(item) {{
        if (!item) return;
        if (['mistake', 'blunder', 'miss'].includes(item.type)) {{
          this.sayFrom('reviewMistake', 'roast', false);
        }} else if (['brilliant', 'great'].includes(item.type)) {{
          this.sayFrom('reviewGood', 'shock', false);
        }}
      }}
    }}

    /**
     * Main Chess Application Manager
     */
    class ChessGameManager {{
      constructor() {{
        this.chess = new Chess();
        this.clock = new PrecisionClock();
        this.engine = new ChessEngineController();
        this.mascot = new JeevanMascotController(this);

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

        this.hintsRemaining = 4;
        this.currentHint = null; // {{ fen, from, to, san }}
        this.isFetchingHint = false;

        this.review = new GameReviewManager(this);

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
        document.getElementById('btn-hint').addEventListener('click', () => this.suggestBestMove());
        document.getElementById('btn-resign').addEventListener('click', () => this.resignGame());

        document.getElementById('btn-play-again').addEventListener('click', () => {{
          document.getElementById('result-modal').classList.remove('active');
          this.openSetupModal();
        }});

        document.getElementById('btn-start-game-review').addEventListener('click', () => {{
          this.review.start();
        }});
        document.getElementById('btn-open-review').addEventListener('click', () => {{
          this.review.start();
        }});
        document.getElementById('btn-exit-review').addEventListener('click', () => {{
          this.review.exit();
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
        if (this.review) this.review.exit();
        this.engine.stop();
        this.engine.newGame();
        this.chess.reset();
        this.isGameOver = false;
        this.selectedSquare = null;
        this.legalMovesForSelected = [];
        this.lastMove = null;
        this.pendingMoveAnimation = null;
        this.hintsRemaining = 4;
        this.isFetchingHint = false;
        this.clearHint(false);
        this.updateHintButton();

        this.renderBoard();
        this.renderMoveHistory();
        this.renderClocks();
        this.updateGameStatus();

        this.clock.start('w');
        if (this.mascot) this.mascot.onGameStart(this.userColor);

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
        this.clearHint();
        const hist = this.chess.history({{ verbose: true }});
        this.lastMove = hist.length > 0 ? hist[hist.length - 1] : null;

        this.renderBoard();
        this.renderMoveHistory();
        this.updateGameStatus();

        this.clock.activeColor = this.userColor;
        this.clock.lastTimestamp = performance.now();
        this.renderClocks();
        if (this.mascot) this.mascot.onUndoUsed();
      }}

      updateHintButton() {{
        const btn = document.getElementById('btn-hint');
        const countEl = document.getElementById('hint-count');
        if (countEl) countEl.textContent = String(this.hintsRemaining);
        if (btn) {{
          const canUse = !this.isGameOver
            && !this.engine.isThinking
            && !this.isFetchingHint
            && !(this.review && this.review.isActive)
            && this.chess.turn() === this.userColor
            && (this.hintsRemaining > 0 || (this.currentHint && this.currentHint.fen === this.chess.fen()));
          btn.disabled = !canUse;
          btn.title = this.hintsRemaining > 0
            ? `Recommend best move (${{this.hintsRemaining}} of 4 remaining this match)`
            : 'No hints remaining in this match';
        }}
      }}

      clearHint(shouldRenderArrow = true) {{
        this.currentHint = null;
        if (shouldRenderArrow && !(this.review && this.review.isActive)) {{
          const svg = document.getElementById('board-arrow-svg');
          if (svg) svg.innerHTML = '';
        }}
      }}

      renderHintArrow() {{
        if (this.review && this.review.isActive) return;
        const svg = document.getElementById('board-arrow-svg');
        if (!svg) return;
        svg.innerHTML = '';
        if (!this.currentHint || this.currentHint.fen !== this.chess.fen()) return;

        const ranks = this.boardOrientation === 'w' ? ['8','7','6','5','4','3','2','1'] : ['1','2','3','4','5','6','7','8'];
        const files = this.boardOrientation === 'w' ? ['a','b','c','d','e','f','g','h'] : ['h','g','f','e','d','c','b','a'];
        const centerOf = (sq) => ({{
          x: files.indexOf(sq[0]) * 100 + 50,
          y: ranks.indexOf(sq[1]) * 100 + 50
        }});

        const p1 = centerOf(this.currentHint.from);
        const p2 = centerOf(this.currentHint.to);
        const angle = Math.atan2(p2.y - p1.y, p2.x - p1.x);
        const endX = p2.x - Math.cos(angle) * 22;
        const endY = p2.y - Math.sin(angle) * 22;

        svg.innerHTML = `
          <defs>
            <marker id="arrowHintGold" markerWidth="4" markerHeight="4" refX="2.5" refY="2" orient="auto">
              <polygon points="0 0, 4 2, 0 4" fill="#e5b85d" />
            </marker>
          </defs>
          <line x1="${{p1.x}}" y1="${{p1.y}}" x2="${{endX}}" y2="${{endY}}"
                stroke="rgba(229, 184, 93, 0.92)" stroke-width="16" stroke-linecap="round"
                marker-end="url(#arrowHintGold)" />
        `;
      }}

      async suggestBestMove() {{
        if (this.isGameOver || this.engine.isThinking || this.isFetchingHint) return;
        if (this.review && this.review.isActive) return;
        if (this.chess.turn() !== this.userColor) {{
          showToast("Wait for your turn to get a move recommendation.");
          return;
        }}

        const fenNow = this.chess.fen();
        // Do not charge another hint if already computed for this exact position
        if (this.currentHint && this.currentHint.fen === fenNow) {{
          this.renderBoard();
          showToast(`💡 Recommended move: ${{this.currentHint.san}} (${{this.hintsRemaining}} left)`);
          return;
        }}

        if (this.hintsRemaining <= 0) {{
          showToast("You have used all 4 move recommendations for this match.");
          this.updateHintButton();
          return;
        }}

        this.isFetchingHint = true;
        this.updateHintButton();
        document.getElementById('game-status-text').textContent = "Calculating best move...";

        const uciMoves = this.chess.history({{ verbose: true }}).map(
          m => m.from + m.to + (m.promotion || '')
        );
        this.engine.setMultiPV(1);
        const res = await this.engine.analyzePosition(uciMoves, 85);
        this.isFetchingHint = false;

        // Abort if game state changed while waiting
        if (this.isGameOver || this.chess.fen() !== fenNow || (this.review && this.review.isActive)) {{
          this.updateHintButton();
          return;
        }}

        const uci = (res && (res.bestmove || (res.pv1 && res.pv1.move))) || null;
        if (!uci) {{
          this.updateHintButton();
          this.updateGameStatus();
          return;
        }}

        const from = uci.slice(0, 2);
        const to = uci.slice(2, 4);
        const promotion = uci.length > 4 ? uci[4].toLowerCase() : undefined;

        const tmp = new Chess(fenNow);
        const legalRes = tmp.move({{ from, to, promotion }});
        if (!legalRes) {{
          this.updateHintButton();
          this.updateGameStatus();
          return;
        }}

        this.hintsRemaining = Math.max(0, this.hintsRemaining - 1);
        this.currentHint = {{ fen: fenNow, from, to, san: legalRes.san }};
        this.updateHintButton();
        this.renderBoard();
        this.updateGameStatus();
        if (this.mascot) this.mascot.onHintUsed(this.hintsRemaining);
        showToast(`💡 Recommended: ${{legalRes.san}} (${{this.hintsRemaining}} of 4 left)`);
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
        if (this.mascot) this.mascot.onBotThinking();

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
          console.error("Illegal move returned by engine:", moveData);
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

        if (this.mascot) this.mascot.onBotMove(moveRes, this.chess);
        this.updateGameStatus();
      }}

      handleSquareClick(square) {{
        // Support Retry Move mode inside Game Review
        if (this.review && this.review.isActive) {{
          if (!this.review.isRetryMode || this.review.isCheckingRetry) return;
          const activeChess = this.review.displayChess;
          const activeColor = this.review.retryColor;
          if (activeChess.turn() !== activeColor) return;

          const piece = activeChess.get(square);
          if (piece && piece.color === activeColor) {{
            if (this.selectedSquare === square) {{
              this.selectedSquare = null;
              this.legalMovesForSelected = [];
            }} else {{
              this.selectedSquare = square;
              this.legalMovesForSelected = activeChess.moves({{ square, verbose: true }});
            }}
            this.renderBoard();
            return;
          }}

          if (this.selectedSquare) {{
            const isLegal = this.legalMovesForSelected.some(m => m.to === square);
            if (isLegal) {{
              const movingPiece = activeChess.get(this.selectedSquare);
              const isPawn = movingPiece && movingPiece.type === 'p';
              const isPromotionRank = (activeColor === 'w' && square[1] === '8') || (activeColor === 'b' && square[1] === '1');
              if (isPawn && isPromotionRank) {{
                this.showPromotionModal(this.selectedSquare, square, activeColor);
                return;
              }}
              this.review.handleRetryMove(this.selectedSquare, square);
            }} else {{
              this.selectedSquare = null;
              this.legalMovesForSelected = [];
              this.renderBoard();
            }}
          }}
          return;
        }}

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
              this.showPromotionModal(this.selectedSquare, square, this.userColor);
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

      showPromotionModal(from, to, promoColor = this.userColor) {{
        this.pendingPromotion = {{ from, to }};
        const modal = document.getElementById('promo-modal');
        const container = document.getElementById('promo-choices');
        container.innerHTML = '';

        const promoPieces = ['q', 'r', 'b', 'n'];
        promoPieces.forEach(p => {{
          const btn = document.createElement('button');
          btn.className = 'promo-btn';
          const pieceKey = (promoColor === 'w' ? 'w' : 'b') + p.toUpperCase();
          btn.innerHTML = `<svg viewBox="0 0 45 45">${{PIECE_SVGS[pieceKey]}}</svg>`;
          btn.addEventListener('click', () => {{
            modal.classList.remove('active');
            if (this.review && this.review.isActive && this.review.isRetryMode) {{
              this.review.handleRetryMove(from, to, p);
            }} else {{
              this.executePlayerMove(from, to, p);
            }}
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
        this.clearHint();

        this.clock.switchTurn();

        if (moveRes.captured) sound.capture();
        else sound.move();

        if (this.chess.inCheck()) sound.check();

        this.renderBoard();
        this.renderMoveHistory();

        if (this.checkGameCompletion()) return;

        if (this.mascot) this.mascot.onUserMove(moveRes, this.chess);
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
        this.clearHint();
        this.updateHintButton();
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
        if (this.mascot) this.mascot.onGameOver(reason, winner, this.userColor);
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
          this.updateHintButton();
          return;
        }}

        const isUserTurn = this.chess.turn() === this.userColor;
        const inCheck = this.chess.inCheck();

        userBar.classList.toggle('turn-active', isUserTurn);
        oppBar.classList.toggle('turn-active', !isUserTurn);
        this.updateHintButton();

        if (isUserTurn) {{
          const hintNote = (this.currentHint && this.currentHint.fen === this.chess.fen())
            ? ` — Recommended: ${{this.currentHint.san}}`
            : '';
          statusEl.textContent = (inCheck ? "Check! Your turn" : "Your turn") + hintNote;
        }} else {{
          statusEl.textContent = inCheck ? "Check! Jeevan Kundu is thinking..." : "Jeevan Kundu is thinking...";
        }}
      }}

      renderBoard() {{
        const boardEl = document.getElementById('board');
        boardEl.innerHTML = '';

        const inReview = !!(this.review && this.review.isActive);
        const activeChess = inReview ? this.review.displayChess : this.chess;
        const activeLastMove = inReview ? this.review.getActiveLastMove() : this.lastMove;
        const reviewBadge = inReview ? this.review.getActiveBadge() : null;
        const interactiveColor = inReview
          ? (this.review.isRetryMode && !this.review.isCheckingRetry ? this.review.retryColor : null)
          : ((!this.isGameOver && !this.engine.isThinking && activeChess.turn() === this.userColor) ? this.userColor : null);

        const ranks = this.boardOrientation === 'w' ? ['8','7','6','5','4','3','2','1'] : ['1','2','3','4','5','6','7','8'];
        const files = this.boardOrientation === 'w' ? ['a','b','c','d','e','f','g','h'] : ['h','g','f','e','d','c','b','a'];

        let checkSquare = null;
        if (activeChess.inCheck()) {{
          const turn = activeChess.turn();
          for (let r = 1; r <= 8; r++) {{
            for (let f of ['a','b','c','d','e','f','g','h']) {{
              const p = activeChess.get(f + r);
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

            if (activeLastMove && (activeLastMove.from === sqName || activeLastMove.to === sqName)) {{
              sqDiv.classList.add('last-move');
            }}

            if (this.selectedSquare === sqName) {{
              sqDiv.classList.add('selected');
            }}

            if (checkSquare === sqName) {{
              sqDiv.classList.add('in-check');
            }}

            if (!inReview && this.currentHint && this.currentHint.fen === activeChess.fen() && (this.currentHint.from === sqName || this.currentHint.to === sqName)) {{
              sqDiv.classList.add('hint-sq');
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

            const piece = activeChess.get(sqName);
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
              if (interactiveColor && piece.color === interactiveColor) {{
                pieceDiv.setAttribute('draggable', 'true');
                pieceDiv.addEventListener('dragstart', (e) => {{
                  this.draggedFromSquare = sqName;
                  this.selectedSquare = sqName;
                  this.legalMovesForSelected = activeChess.moves({{ square: sqName, verbose: true }});
                  e.dataTransfer.setData('text/plain', sqName);
                  e.dataTransfer.effectAllowed = 'move';
                  document.querySelectorAll('.square').forEach(el => {{
                    el.classList.remove('selected');
                    el.querySelectorAll('.legal-dot, .legal-capture').forEach(m => m.remove());
                    if (el.dataset.square === sqName) el.classList.add('selected');
                    const targetMove = this.legalMovesForSelected.find(m => m.to === el.dataset.square);
                    if (targetMove) {{
                      const hasCap = !!activeChess.get(el.dataset.square);
                      const marker = document.createElement('div');
                      marker.className = hasCap ? 'legal-capture' : 'legal-dot';
                      el.appendChild(marker);
                    }}
                  }});
                }});
              }}
              sqDiv.appendChild(pieceDiv);
            }}

            // Chess.com-style square classification badge in Game Review
            if (reviewBadge && reviewBadge.square === sqName) {{
              const bDiv = document.createElement('div');
              bDiv.className = `move-badge-sq ${{reviewBadge.meta.cls}}`;
              bDiv.textContent = reviewBadge.meta.icon;
              bDiv.title = reviewBadge.meta.label;
              sqDiv.appendChild(bDiv);
            }}

            // Drag over / drop
            sqDiv.addEventListener('dragover', (e) => {{
              e.preventDefault();
              e.dataTransfer.dropEffect = 'move';
            }});
            sqDiv.addEventListener('drop', (e) => {{
              e.preventDefault();
              const fromSq = e.dataTransfer.getData('text/plain') || this.draggedFromSquare;
              if (fromSq && fromSq !== sqName && interactiveColor) {{
                const isLegal = this.legalMovesForSelected.some(m => m.to === sqName);
                if (isLegal) {{
                  const movingPiece = activeChess.get(fromSq);
                  const isPawn = movingPiece && movingPiece.type === 'p';
                  const isPromotionRank = (interactiveColor === 'w' && sqName[1] === '8') || (interactiveColor === 'b' && sqName[1] === '1');
                  if (isPawn && isPromotionRank) {{
                    this.showPromotionModal(fromSq, sqName, interactiveColor);
                    return;
                  }}
                  if (inReview && this.review.isRetryMode) {{
                    this.review.handleRetryMove(fromSq, sqName);
                  }} else {{
                    this.executePlayerMove(fromSq, sqName, 'q', true);
                  }}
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

        if (!inReview) {{
          this.renderHintArrow();
        }}
        this.renderMaterialStats(activeChess);
      }}

      renderMaterialStats(chessInst) {{
        // Official FIDE & Chess.com piece point values
        const PIECE_VALUES = {{ p: 1, n: 3, b: 3, r: 5, q: 9, k: 0 }};
        const ORDER = {{ q: 0, r: 1, b: 2, n: 3, p: 4 }};

        const stats = {{
          w: {{ points: 0, count: 0, capturedOpp: [] }},
          b: {{ points: 0, count: 0, capturedOpp: [] }}
        }};

        // Count remaining pieces and points on the board
        const board = chessInst.board();
        for (let r = 0; r < 8; r++) {{
          for (let f = 0; f < 8; f++) {{
            const sq = board[r][f];
            if (sq) {{
              stats[sq.color].count++;
              stats[sq.color].points += PIECE_VALUES[sq.type] || 0;
            }}
          }}
        }}

        // Collect captured pieces from move history (handles promotions accurately!)
        const hist = chessInst.history({{ verbose: true }});
        for (const m of hist) {{
          if (m.captured) {{
            const victimColor = m.color === 'w' ? 'b' : 'w';
            stats[m.color].capturedOpp.push({{
              type: m.captured,
              color: victimColor
            }});
          }}
        }}

        const sortCaptures = (arr) => arr.sort((a, b) => (ORDER[a.type] ?? 9) - (ORDER[b.type] ?? 9));
        sortCaptures(stats.w.capturedOpp);
        sortCaptures(stats.b.capturedOpp);

        const renderTeamRow = (color, pillId, stripId, advId) => {{
          const pill = document.getElementById(pillId);
          const strip = document.getElementById(stripId);
          const adv = document.getElementById(advId);
          if (!pill || !strip || !adv) return;

          const s = stats[color];
          const oppColor = color === 'w' ? 'b' : 'w';
          const diff = s.points - stats[oppColor].points;

          pill.textContent = `${{s.points}} pts • ${{s.count}} pcs`;

          strip.innerHTML = '';
          let prevType = null;
          s.capturedOpp.forEach((cap, i) => {{
            const span = document.createElement('span');
            const cls = i === 0 ? '' : (cap.type === prevType ? 'same-type' : 'new-type');
            span.className = `captured-piece-icon ${{cls}}`;
            const key = cap.color + cap.type.toUpperCase();
            span.innerHTML = `<svg viewBox="0 0 45 45">${{PIECE_SVGS[key] || ''}}</svg>`;
            span.title = `Captured ${{cap.type.toUpperCase()}} (${{PIECE_VALUES[cap.type]}} pt${{PIECE_VALUES[cap.type] > 1 ? 's' : ''}})`;
            strip.appendChild(span);
            prevType = cap.type;
          }});

          if (diff > 0) {{
            adv.textContent = `+${{diff}}`;
            adv.style.display = 'inline-block';
          }} else {{
            adv.style.display = 'none';
          }}
        }};

        const oppColor = this.userColor === 'w' ? 'b' : 'w';
        renderTeamRow(this.userColor, 'user-material-pill', 'user-captured-strip', 'user-material-adv');
        renderTeamRow(oppColor, 'opponent-material-pill', 'opponent-captured-strip', 'opponent-material-adv');
      }}

      renderMoveHistory() {{
        const box = document.getElementById('move-list-box');
        box.innerHTML = '';

        const history = this.chess.history({{ verbose: true }});
        const revBtn = document.getElementById('btn-open-review');
        if (revBtn) revBtn.disabled = history.length < 1;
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
