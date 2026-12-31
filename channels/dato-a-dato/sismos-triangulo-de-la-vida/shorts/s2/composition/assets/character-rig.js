/* Dato vs Dato — Cel-shaded permanent-cast cutout rig v2 (pure HTML+SVG).
 *
 * Pure function contract (HyperFrames `hf-seek` safe):
 *   - No requestAnimationFrame, no Date.now(), no Math.random().
 *   - Permanent cast: DATO (female science host, #03F7FD) & MITO (male curious host, #FD8B03).
 */
(function (global) {
  "use strict";

  const PALETTES = {
    dato: {
      accent: "#03F7FD",
      accentSoft: "#6CFBFF",
      jacket: "#1B3B48",
      jacketShadow: "#112832",
      jacketHi: "#2B596B",
      shirt: "#E8F4F6",
      skin: "#F4C9A7",
      skinShadow: "#D7A17A",
      skinHi: "#FDE2CB",
      hair: "#1B232D",
      hairHi: "#314254",
      outline: "#0B0E12",
      eyeIris: "#16505C",
      badgeText: "DATO",
      glasses: true,
    },
    mito: {
      accent: "#FD8B03",
      accentSoft: "#FFC06E",
      jacket: "#4A2E20",
      jacketShadow: "#321D13",
      jacketHi: "#66412E",
      shirt: "#231915",
      skin: "#EAB892",
      skinShadow: "#C8916A",
      skinHi: "#F7D1B3",
      hair: "#2D1E17",
      hairHi: "#4D3529",
      outline: "#0B0E12",
      eyeIris: "#4D2B18",
      badgeText: "MITO",
      glasses: false,
    },
  };

  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }

  function svgEl(tag, attrs) {
    const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
    if (attrs) {
      for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, String(v));
    }
    return el;
  }

  function buildMouthPaths(mouthIdx, emotion, outline) {
    const m = clamp(Math.round(mouthIdx || 0), 0, 3);
    if (emotion === "sad") {
      if (m === 0) return `<path d="M134,151 Q150,141 166,151" fill="none" stroke="${outline}" stroke-width="4.2" stroke-linecap="round"/>`;
      if (m === 1) return `<path d="M134,152 Q150,139 166,152 Q150,148 134,152 Z" fill="#3D1A1F" stroke="${outline}" stroke-width="3.6" stroke-linejoin="round"/>`;
      if (m === 2) return `<path d="M132,153 Q150,135 168,153 Q150,159 132,153 Z" fill="#3D1A1F" stroke="${outline}" stroke-width="3.6" stroke-linejoin="round"/><path d="M140,152 Q150,146 160,152" fill="#DE6470"/>`;
      return `<ellipse cx="150" cy="149" rx="11.5" ry="11" fill="#3D1A1F" stroke="${outline}" stroke-width="3.6"/>`;
    }
    if (emotion === "surprised" || emotion === "afraid") {
      if (m === 0) return `<ellipse cx="150" cy="148" rx="7.5" ry="5.5" fill="#3D1A1F" stroke="${outline}" stroke-width="3.6"/>`;
      if (m === 1) return `<ellipse cx="150" cy="149" rx="9.5" ry="9.5" fill="#3D1A1F" stroke="${outline}" stroke-width="3.6"/>`;
      if (m === 2) return `<ellipse cx="150" cy="150" rx="12" ry="13.5" fill="#3D1A1F" stroke="${outline}" stroke-width="3.8"/><path d="M142,158 Q150,152 158,158" fill="#E36874"/>`;
      return `<ellipse cx="150" cy="150" rx="15" ry="17" fill="#3D1A1F" stroke="${outline}" stroke-width="4"/><path d="M139,161 Q150,154 161,161" fill="#E36874"/><path d="M140,139 Q150,143 160,139" fill="#F6FAFB"/>`;
    }
    if (emotion === "happy") {
      if (m === 0) return `<path d="M131,143 Q150,157 169,143" fill="none" stroke="${outline}" stroke-width="4.2" stroke-linecap="round"/><path d="M135,147 Q150,154 165,147" fill="none" stroke="#FFFFFF" stroke-width="1.4" opacity="0.25"/>`;
      if (m === 1) return `<path d="M130,142 Q150,159 170,142 Z" fill="#F7FAFB" stroke="${outline}" stroke-width="3.6" stroke-linejoin="round"/>`;
      if (m === 2) return `<path d="M128,140 Q150,168 172,140 Z" fill="#3D1A1F" stroke="${outline}" stroke-width="3.8" stroke-linejoin="round"/><path d="M132,141 H168 L165,147 H135 Z" fill="#F7FAFB"/><path d="M139,155 Q150,149 161,155 Q150,162 139,155 Z" fill="#E86E78"/>`;
      return `<path d="M125,138 Q150,174 175,138 Z" fill="#3D1A1F" stroke="${outline}" stroke-width="4"/><path d="M130,139 H170 L166,147 H134 Z" fill="#F7FAFB"/><path d="M137,158 Q150,150 163,158 Q150,166 137,158 Z" fill="#E86E78"/>`;
    }
    // neutral / calm
    if (m === 0) return `<path d="M135,146 Q150,150 165,146" fill="none" stroke="${outline}" stroke-width="4" stroke-linecap="round"/>`;
    if (m === 1) return `<path d="M134,145 Q150,154 166,145 Q150,148 134,145 Z" fill="#3D1A1F" stroke="${outline}" stroke-width="3.6" stroke-linejoin="round"/>`;
    if (m === 2) return `<path d="M133,143 Q150,160 167,143 Z" fill="#3D1A1F" stroke="${outline}" stroke-width="3.6" stroke-linejoin="round"/><path d="M138,144 H162 L160,148 H140 Z" fill="#F7FAFB"/>`;
    return `<ellipse cx="150" cy="149" rx="12" ry="11" fill="#3D1A1F" stroke="${outline}" stroke-width="3.8"/><path d="M142,155 Q150,150 158,155" fill="#E36874"/>`;
  }

  function buildPropMarkup(prop, accent, outline) {
    if (prop === "question") {
      return `<g transform="translate(234,36)">
        <circle cx="0" cy="0" r="24" fill="#181C22" stroke="${accent}" stroke-width="4"/>
        <circle cx="0" cy="0" r="20" fill="none" stroke="${accent}" stroke-width="1.5" opacity="0.35"/>
        <text data-layout-ignore x="0" y="10" text-anchor="middle" font-family="Outfit, sans-serif" font-weight="800" font-size="30" fill="${accent}">?</text>
      </g>`;
    }
    if (prop === "exclaim") {
      return `<g transform="translate(234,36)">
        <polygon points="0,-27 24,20 -24,20" fill="${accent}" stroke="${outline}" stroke-width="4.2" stroke-linejoin="round"/>
        <text data-layout-ignore x="0" y="13" text-anchor="middle" font-family="Outfit, sans-serif" font-weight="900" font-size="24" fill="${outline}">!</text>
      </g>`;
    }
    if (prop === "check") {
      return `<g transform="translate(234,36)">
        <circle cx="0" cy="0" r="23" fill="#18A87A" stroke="${outline}" stroke-width="4.2"/>
        <path d="M-10,1 L-3,8 L11,-8" fill="none" stroke="#F7FAFB" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
      </g>`;
    }
    return "";
  }

  function mount(container, opts) {
    const options = opts || {};
    const role = options.role === "mito" ? "mito" : "dato";
    const p = PALETTES[role];
    const blinkSeed = Number(options.blinkSeed || (role === "mito" ? 1.45 : 0.0));
    const facing = role === "mito" ? -1 : 1;

    container.innerHTML = "";
    const svg = svgEl("svg", {
      viewBox: "0 0 300 326",
      width: "100%",
      height: "100%",
      class: "dd-char-svg",
      "aria-label": `Presentador ${p.badgeText}`,
    });

    const isDato = role === "dato";

    const hairBack = isDato
      ? `<!-- Flowing shoulder-length bob + side ponytail -->
         <path d="M77,112 Q74,40 150,38 Q226,40 223,112 Q238,168 216,208 Q198,200 194,174 L106,174 Q102,200 84,208 Q62,168 77,112 Z"
               fill="${p.hair}" stroke="${p.outline}" stroke-width="5" stroke-linejoin="round"/>
         <path d="M210,100 Q246,108 242,158 Q236,184 218,188 Q226,154 215,128 Z"
               fill="${p.hair}" stroke="${p.outline}" stroke-width="4.6" stroke-linejoin="round"/>
         <path d="M222,110 Q238,124 234,154" fill="none" stroke="${p.hairHi}" stroke-width="5" stroke-linecap="round" opacity="0.65"/>
         <ellipse cx="212" cy="107" rx="9" ry="7.5" fill="${p.accent}" stroke="${p.outline}" stroke-width="3.2"/>
         <path d="M79,112 Q78,56 116,44" fill="none" stroke="${p.accentSoft}" stroke-width="3" stroke-linecap="round" opacity="0.5"/>`
      : "";

    const hairFront = isDato
      ? `<path d="M90,108 Q96,46 152,48 Q207,48 210,106 Q188,74 162,84 Q124,66 90,108 Z"
               fill="${p.hair}" stroke="${p.outline}" stroke-width="4.8" stroke-linejoin="round"/>
         <!-- Soft specular hair sweep + cyan clip -->
         <path d="M108,78 Q132,58 164,62" fill="none" stroke="${p.hairHi}" stroke-width="6" stroke-linecap="round" opacity="0.7"/>
         <rect x="100" y="79" width="22" height="6" rx="3" transform="rotate(-18 111 82)" fill="${p.accent}" stroke="${p.outline}" stroke-width="2.2"/>
         <path d="M182,60 Q198,66 205,86" fill="none" stroke="${p.accent}" stroke-width="2.6" stroke-linecap="round" opacity="0.75"/>`
      : `<path d="M89,108 Q88,46 150,42 Q212,46 211,108 Q196,74 150,76 Q104,74 89,108 Z"
               fill="${p.hair}" stroke="${p.outline}" stroke-width="5" stroke-linejoin="round"/>
         <path d="M118,46 L132,26 L146,44 L164,22 L178,44 L196,34 L190,56"
               fill="${p.hair}" stroke="${p.outline}" stroke-width="4.6" stroke-linejoin="round"/>
         <path d="M114,72 Q146,54 182,62" fill="none" stroke="${p.hairHi}" stroke-width="6.5" stroke-linecap="round" opacity="0.65"/>
         <path d="M90,100 Q92,62 120,48" fill="none" stroke="${p.accentSoft}" stroke-width="3" stroke-linecap="round" opacity="0.45"/>`;

    const faceMarkup = isDato
      ? `<path d="M97,108 Q97,57 150,57 Q203,57 203,108 L200,130 Q194,173 150,174 Q106,173 100,130 Z"
               fill="${p.skin}" stroke="${p.outline}" stroke-width="4.8" stroke-linejoin="round"/>
         <!-- Cel shadow side + highlight -->
         <path d="M184,82 Q200,102 197,130 Q191,164 156,171 Q182,158 187,128 Q190,104 184,82 Z" fill="${p.skinShadow}" opacity="0.55"/>
         <path d="M108,82 Q102,102 104,128" fill="none" stroke="${p.skinHi}" stroke-width="5" stroke-linecap="round" opacity="0.45"/>
         <!-- Rim light -->
         <path d="M201,110 L199,130 Q195,156 176,167" fill="none" stroke="${p.accent}" stroke-width="2.4" stroke-linecap="round" opacity="0.6"/>`
      : `<path d="M91,106 Q91,55 150,55 Q209,55 209,106 L206,140 Q200,176 150,177 Q100,176 94,140 Z"
               fill="${p.skin}" stroke="${p.outline}" stroke-width="5.2" stroke-linejoin="round"/>
         <!-- Cel shadow & jaw stubble -->
         <path d="M96,138 Q103,172 150,174 Q197,172 204,138 Q191,160 150,162 Q109,160 96,138 Z" fill="#5B3F31" opacity="0.20"/>
         <path d="M98,84 Q93,110 96,138 Q101,158 118,169 Q104,154 102,132 Q101,108 98,84 Z" fill="${p.skinShadow}" opacity="0.55"/>
         <!-- Warm rim light -->
         <path d="M92,106 L94,138 Q98,160 116,170" fill="none" stroke="${p.accent}" stroke-width="2.5" stroke-linecap="round" opacity="0.6"/>`;

    const noseMarkup = isDato
      ? `<path d="M150,121 Q146,130 151,133" fill="none" stroke="${p.skinShadow}" stroke-width="3" stroke-linecap="round"/>`
      : `<path d="M150,118 L146,132 Q151,136 156,132" fill="none" stroke="${p.skinShadow}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>`;

    const lashesMarkup = isDato
      ? [`<path d="M113,109 L107,104 M116,106 L112,100" stroke="${p.outline}" stroke-width="3" stroke-linecap="round"/>`,
         `<path d="M187,109 L193,104 M184,106 L188,100" stroke="${p.outline}" stroke-width="3" stroke-linecap="round"/>`]
      : ["", ""];

    const bodyMarkup = isDato
      ? `<!-- Female tailored blazer with cel shading & lapels -->
         <path d="M104,298 L111,206 Q116,184 150,184 Q184,184 189,206 L196,298 Z"
               fill="${p.jacket}" stroke="${p.outline}" stroke-width="5" stroke-linejoin="round"/>
         <path d="M170,188 Q186,196 189,212 L195,296 L176,296 Z" fill="${p.jacketShadow}" opacity="0.8"/>
         <path d="M128,185 L150,236 L172,185 Z" fill="${p.shirt}" stroke="${p.outline}" stroke-width="3.6" stroke-linejoin="round"/>
         <!-- Lapels -->
         <path d="M124,186 L138,220 L118,232 L113,204 Z" fill="${p.jacketHi}" stroke="${p.outline}" stroke-width="3.4" stroke-linejoin="round"/>
         <path d="M176,186 L162,220 L182,232 L187,204 Z" fill="${p.jacketHi}" stroke="${p.outline}" stroke-width="3.4" stroke-linejoin="round"/>
         <!-- DD science pin & cyan scarf dot -->
         <circle cx="150" cy="204" r="5" fill="${p.accent}" stroke="${p.outline}" stroke-width="2.4"/>
         <rect x="163" y="238" width="22" height="12" rx="3.5" fill="${p.accent}" stroke="${p.outline}" stroke-width="2.5"/>
         <text data-layout-ignore x="174" y="247" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="8" fill="${p.outline}">DD</text>
         <!-- Slim neck with cast shadow -->
         <rect x="140" y="164" width="20" height="26" rx="7" fill="${p.skin}" stroke="${p.outline}" stroke-width="4.2"/>
         <path d="M141,166 Q150,178 159,166 Z" fill="${p.skinShadow}" opacity="0.7"/>
         <!-- Rim highlight -->
         <path d="M188,208 L195,290" fill="none" stroke="${p.accent}" stroke-width="2.4" opacity="0.5"/>`
      : `<!-- Male broad zip hoodie with layered hood collar & cel shading -->
         <path d="M80,298 L87,204 Q93,178 150,178 Q207,178 213,204 L220,298 Z"
               fill="${p.jacket}" stroke="${p.outline}" stroke-width="5.4" stroke-linejoin="round"/>
         <path d="M83,296 L92,206 Q97,190 112,184 L106,296 Z" fill="${p.jacketShadow}" opacity="0.75"/>
         <path d="M188,184 Q205,192 212,208 L218,296 L194,296 Z" fill="${p.jacketHi}" opacity="0.45"/>
         <!-- Inner tee & zipper -->
         <path d="M122,180 L150,214 L178,180 Z" fill="${p.shirt}" stroke="${p.outline}" stroke-width="4" stroke-linejoin="round"/>
         <line x1="150" y1="214" x2="150" y2="296" stroke="${p.outline}" stroke-width="3.6"/>
         <rect x="146" y="218" width="8" height="10" rx="2" fill="${p.accent}" stroke="${p.outline}" stroke-width="2"/>
         <!-- Raised hoodie collar + orange drawstrings -->
         <path d="M110,182 Q150,206 190,182" fill="none" stroke="${p.jacketHi}" stroke-width="11" stroke-linecap="round"/>
         <path d="M110,182 Q150,206 190,182" fill="none" stroke="${p.outline}" stroke-width="3.2" stroke-linecap="round"/>
         <path d="M127,193 L123,238 M173,193 L177,238" stroke="${p.accent}" stroke-width="4.6" stroke-linecap="round"/>
         <rect x="120" y="236" width="6" height="8" rx="2" fill="${p.accentSoft}" stroke="${p.outline}" stroke-width="1.8"/>
         <rect x="174" y="236" width="6" height="8" rx="2" fill="${p.accentSoft}" stroke="${p.outline}" stroke-width="1.8"/>
         <!-- Neck with cast shadow -->
         <rect x="132" y="160" width="36" height="28" rx="9" fill="${p.skin}" stroke="${p.outline}" stroke-width="4.8"/>
         <path d="M134,162 Q150,178 166,162 Z" fill="${p.skinShadow}" opacity="0.72"/>
         <!-- Rim highlight -->
         <path d="M88,206 L81,290" fill="none" stroke="${p.accent}" stroke-width="2.6" opacity="0.55"/>`;

    const glassesMarkup = p.glasses
      ? `<g class="glasses">
           <rect x="104" y="100" width="40" height="29" rx="11" fill="rgba(3,247,253,0.10)" stroke="${p.accent}" stroke-width="3.6"/>
           <rect x="156" y="100" width="40" height="29" rx="11" fill="rgba(3,247,253,0.10)" stroke="${p.accent}" stroke-width="3.6"/>
           <line x1="144" y1="114" x2="156" y2="114" stroke="${p.accent}" stroke-width="3.6"/>
           <path d="M111,106 L120,123" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" opacity="0.45"/>
           <path d="M163,106 L172,123" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" opacity="0.45"/>
         </g>`
      : "";

    const earMarkup = isDato
      ? `<circle cx="94" cy="118" r="10.5" fill="${p.skinShadow}" stroke="${p.outline}" stroke-width="4"/>
         <circle cx="206" cy="118" r="10.5" fill="${p.skinShadow}" stroke="${p.outline}" stroke-width="4"/>
         <circle cx="94" cy="131" r="4.6" fill="${p.accent}" stroke="${p.outline}" stroke-width="2.2"/>
         <circle cx="206" cy="131" r="4.6" fill="${p.accent}" stroke="${p.outline}" stroke-width="2.2"/>`
      : `<circle cx="88" cy="119" r="13" fill="${p.skinShadow}" stroke="${p.outline}" stroke-width="4.4"/>
         <circle cx="212" cy="119" r="13" fill="${p.skinShadow}" stroke="${p.outline}" stroke-width="4.4"/>
         <path d="M84,116 Q88,120 84,124" fill="none" stroke="${p.outline}" stroke-width="2.2" opacity="0.45"/>
         <path d="M216,116 Q212,120 216,124" fill="none" stroke="${p.outline}" stroke-width="2.2" opacity="0.45"/>`;

    const armX = isDato ? [108, 82, 192, 218] : [88, 66, 212, 234];
    const armW = isDato ? [24, 15, 11] : [31, 21, 13.5];

    svg.innerHTML = `
      <ellipse class="dd-shadow" cx="150" cy="306" rx="${isDato ? 68 : 82}" ry="11" fill="rgba(0,0,0,0.48)"/>
      <g class="dd-root">
        <g class="dd-body">
          <!-- Left arm -->
          <g class="dd-arm-l">
            <path d="M${armX[0]},204 Q${armX[1] - 6},232 ${armX[1]},266" fill="none" stroke="${p.outline}" stroke-width="${armW[0]}" stroke-linecap="round"/>
            <path d="M${armX[0]},204 Q${armX[1] - 6},232 ${armX[1]},266" fill="none" stroke="${p.jacket}" stroke-width="${armW[1]}" stroke-linecap="round"/>
            <circle cx="${armX[1]}" cy="268" r="${armW[2]}" fill="${p.skin}" stroke="${p.outline}" stroke-width="4.2"/>
            <circle cx="${armX[1] + (isDato ? 4 : 5)}" cy="266" r="4" fill="${p.skinHi}" opacity="0.5"/>
          </g>
          <!-- Right arm -->
          <g class="dd-arm-r">
            <path d="M${armX[2]},204 Q${armX[3] + 6},232 ${armX[3]},266" fill="none" stroke="${p.outline}" stroke-width="${armW[0]}" stroke-linecap="round"/>
            <path d="M${armX[2]},204 Q${armX[3] + 6},232 ${armX[3]},266" fill="none" stroke="${p.jacket}" stroke-width="${armW[1]}" stroke-linecap="round"/>
            <circle cx="${armX[3]}" cy="268" r="${armW[2]}" fill="${p.skin}" stroke="${p.outline}" stroke-width="4.2"/>
            <circle cx="${armX[3] - (isDato ? 4 : 5)}" cy="266" r="4" fill="${p.skinHi}" opacity="0.5"/>
          </g>
          ${bodyMarkup}
        </g>

        <!-- Head -->
        <g class="dd-head">
          ${hairBack}
          ${earMarkup}
          ${faceMarkup}
          <ellipse class="dd-cheek-l" cx="115" cy="138" rx="11" ry="6" fill="#F27D82" opacity="${isDato ? "0.32" : "0.14"}"/>
          <ellipse class="dd-cheek-r" cx="185" cy="138" rx="11" ry="6" fill="#F27D82" opacity="${isDato ? "0.32" : "0.14"}"/>
          ${hairFront}
          ${noseMarkup}
          <g class="dd-eyes">
            <g class="dd-eye-l">
              <ellipse cx="125" cy="116" rx="10.5" ry="${isDato ? 12 : 10.5}" fill="#F6FAFB" stroke="${p.outline}" stroke-width="3.5"/>
              <g class="dd-pupil-l">
                <circle cx="126" cy="117" r="6" fill="${p.eyeIris}"/>
                <circle cx="126" cy="117" r="3.2" fill="${p.outline}"/>
                <circle cx="128.5" cy="113.5" r="2.2" fill="#FFFFFF"/>
              </g>
              ${lashesMarkup[0]}
            </g>
            <g class="dd-eye-r">
              <ellipse cx="175" cy="116" rx="10.5" ry="${isDato ? 12 : 10.5}" fill="#F6FAFB" stroke="${p.outline}" stroke-width="3.5"/>
              <g class="dd-pupil-r">
                <circle cx="174" cy="117" r="6" fill="${p.eyeIris}"/>
                <circle cx="174" cy="117" r="3.2" fill="${p.outline}"/>
                <circle cx="176.5" cy="113.5" r="2.2" fill="#FFFFFF"/>
              </g>
              ${lashesMarkup[1]}
            </g>
            <line class="dd-lid-l" x1="113" y1="116" x2="137" y2="116" stroke="${p.outline}" stroke-width="4.8" stroke-linecap="round" opacity="0"/>
            <line class="dd-lid-r" x1="163" y1="116" x2="187" y2="116" stroke="${p.outline}" stroke-width="4.8" stroke-linecap="round" opacity="0"/>
          </g>
          ${glassesMarkup}
          <path class="dd-brow-l" d="M111,96 Q125,91 139,96" fill="none" stroke="${p.outline}" stroke-width="${isDato ? 4.0 : 6.4}" stroke-linecap="round"/>
          <path class="dd-brow-r" d="M161,96 Q175,91 189,96" fill="none" stroke="${p.outline}" stroke-width="${isDato ? 4.0 : 6.4}" stroke-linecap="round"/>
          <g class="dd-mouth"></g>
          <path class="dd-sweat" d="M204,88 Q214,102 204,110 Q194,102 204,88 Z" fill="#63D8FF" stroke="${p.outline}" stroke-width="3" opacity="0"/>
        </g>

        <g class="dd-prop"></g>
      </g>
    `;

    container.appendChild(svg);

    const handle = {
      role,
      facing,
      palette: p,
      blinkSeed,
      armPivotL: armX[0],
      armPivotR: armX[2],
      svg,
      root: svg.querySelector(".dd-root"),
      shadow: svg.querySelector(".dd-shadow"),
      head: svg.querySelector(".dd-head"),
      armL: svg.querySelector(".dd-arm-l"),
      armR: svg.querySelector(".dd-arm-r"),
      eyeL: svg.querySelector(".dd-eye-l"),
      eyeR: svg.querySelector(".dd-eye-r"),
      pupilL: svg.querySelector(".dd-pupil-l"),
      pupilR: svg.querySelector(".dd-pupil-r"),
      lidL: svg.querySelector(".dd-lid-l"),
      lidR: svg.querySelector(".dd-lid-r"),
      browL: svg.querySelector(".dd-brow-l"),
      browR: svg.querySelector(".dd-brow-r"),
      mouth: svg.querySelector(".dd-mouth"),
      sweat: svg.querySelector(".dd-sweat"),
      cheekL: svg.querySelector(".dd-cheek-l"),
      cheekR: svg.querySelector(".dd-cheek-r"),
      prop: svg.querySelector(".dd-prop"),
      _lastMouthKey: "",
      _lastPropKey: "",
    };

    setState(handle, { t: 0, emotion: "neutral", mouth: 0, speaking: false, gesture: "idle", prop: "none" });
    return handle;
  }

  function setState(h, state) {
    const s = state || {};
    const t = Number(s.t || 0);
    const emotion = s.emotion || "neutral";
    const speaking = Boolean(s.speaking);
    const mouth = speaking ? Number(s.mouth || 0) : 0;
    const gesture = s.gesture || "idle";

    const blinkCycle = (t + h.blinkSeed) % 3.2;
    const blinking = blinkCycle > 3.07 && emotion !== "surprised";

    let bobY = Math.sin(t * 2.4 + h.blinkSeed) * 2.5;
    let scaleY = 1 + Math.sin(t * 2.4 + h.blinkSeed) * 0.012;
    let scaleX = 1 - Math.sin(t * 2.4 + h.blinkSeed) * 0.008;
    let shakeX = 0;
    let headRot = Math.sin(t * 1.4 + h.blinkSeed) * 1.6;
    let headY = 0;

    if (emotion === "happy") {
      bobY = -Math.abs(Math.sin(t * (speaking ? 7.0 : 3.4))) * (speaking ? 6.5 : 3.2);
      scaleY = 1 + Math.abs(Math.sin(t * (speaking ? 7.0 : 3.4))) * 0.022;
      scaleX = 1 / scaleY;
      headRot = Math.sin(t * 3.8 + h.blinkSeed) * (speaking ? 4.0 : 2.0);
    } else if (emotion === "surprised") {
      bobY = -8 + Math.sin(t * 12) * 1.4;
      scaleY = 1.035; scaleX = 0.965; headY = -3;
      headRot = h.facing * -3;
    } else if (emotion === "sad") {
      bobY = 5 + Math.sin(t * 1.4) * 1.5;
      scaleY = 0.975; scaleX = 1.025; headY = 7;
      headRot = h.facing * 5.2;
    } else if (emotion === "afraid") {
      shakeX = Math.sin(t * 48) * 2.8;
      bobY = Math.sin(t * 18) * 1.4;
      scaleY = 0.985; scaleX = 1.015; headY = 2;
    } else if (speaking) {
      headRot += Math.sin(t * 6.5) * 2.4;
      headY += Math.abs(Math.sin(t * 6.5)) * 1.8;
    }

    h.root.setAttribute(
      "transform",
      `translate(${shakeX.toFixed(2)}, ${bobY.toFixed(2)}) translate(150,300) scale(${scaleX.toFixed(4)}, ${scaleY.toFixed(4)}) translate(-150,-300)`
    );
    const shScale = clamp(1 - Math.abs(bobY) * 0.014, 0.82, 1.08);
    h.shadow.setAttribute("transform", `translate(150,306) scale(${shScale.toFixed(3)},1) translate(-150,-306)`);
    h.head.setAttribute("transform", `translate(0,${headY.toFixed(2)}) rotate(${headRot.toFixed(2)} 150 170)`);

    let eyeScale = 1.0, pupilScale = 1.0;
    let browL = "M111,96 Q125,91 139,96";
    let browR = "M161,96 Q175,91 189,96";
    let cheekOp = h.role === "dato" ? 0.30 : 0.14;
    let sweatOp = 0;

    if (emotion === "happy") {
      browL = "M110,92 Q125,83 140,92"; browR = "M160,92 Q175,83 190,92";
      cheekOp = h.role === "dato" ? 0.48 : 0.25; eyeScale = 1.04;
    } else if (emotion === "surprised") {
      browL = "M108,86 Q125,75 140,86"; browR = "M160,86 Q175,75 192,86";
      eyeScale = 1.22; pupilScale = 0.74;
    } else if (emotion === "sad") {
      browL = "M110,96 Q125,98 139,88"; browR = "M161,88 Q175,98 190,96";
      cheekOp = 0.08; eyeScale = 0.88;
    } else if (emotion === "afraid") {
      browL = "M110,93 Q125,94 140,82"; browR = "M160,82 Q175,94 190,93";
      eyeScale = 1.18; pupilScale = 0.66; sweatOp = 1;
      h.sweat.setAttribute("transform", `translate(0,${((t * 18) % 10).toFixed(1)})`);
    } else if (emotion === "calm") {
      browL = "M112,97 Q125,95 138,97"; browR = "M162,97 Q175,95 188,97"; eyeScale = 0.93;
    }

    h.browL.setAttribute("d", browL); h.browR.setAttribute("d", browR);
    h.cheekL.setAttribute("opacity", cheekOp.toFixed(2)); h.cheekR.setAttribute("opacity", cheekOp.toFixed(2));
    h.sweat.setAttribute("opacity", String(sweatOp));

    h.eyeL.setAttribute("opacity", blinking ? "0" : "1"); h.eyeR.setAttribute("opacity", blinking ? "0" : "1");
    h.lidL.setAttribute("opacity", blinking ? "1" : "0"); h.lidR.setAttribute("opacity", blinking ? "1" : "0");
    h.eyeL.setAttribute("transform", `translate(125,116) scale(${eyeScale.toFixed(2)}) translate(-125,-116)`);
    h.eyeR.setAttribute("transform", `translate(175,116) scale(${eyeScale.toFixed(2)}) translate(-175,-116)`);
    const lookX = h.facing * (speaking ? 1.8 : 0.6);
    h.pupilL.setAttribute("transform", `translate(${(126 + lookX).toFixed(1)},117) scale(${pupilScale.toFixed(2)}) translate(-126,-117)`);
    h.pupilR.setAttribute("transform", `translate(${(174 + lookX).toFixed(1)},117) scale(${pupilScale.toFixed(2)}) translate(-174,-117)`);

    let rotL = Math.sin(t * 2.2) * 3, rotR = -Math.sin(t * 2.2) * 3;
    if (gesture === "point") { rotR = -104 + Math.sin(t * 6.5) * 6; rotL = 12; }
    else if (gesture === "shrug") { rotL = 40 + Math.sin(t * 3.5) * 4; rotR = -40 - Math.sin(t * 3.5) * 4; }
    else if (gesture === "think") { rotR = -128 + Math.sin(t * 2.8) * 3; rotL = 8; }
    else if (gesture === "cheer") { rotL = 132 + Math.sin(t * 8) * 9; rotR = -132 - Math.sin(t * 8) * 9; }
    else if (emotion === "sad") { rotL = -7; rotR = 7; }
    else if (emotion === "afraid") { rotL = 60 + Math.sin(t * 36) * 5; rotR = -60 - Math.sin(t * 36) * 5; }
    h.armL.setAttribute("transform", `rotate(${rotL.toFixed(2)} ${h.armPivotL} 204)`);
    h.armR.setAttribute("transform", `rotate(${rotR.toFixed(2)} ${h.armPivotR} 204)`);

    const mouthKey = `${emotion}|${Math.round(mouth)}`;
    if (h._lastMouthKey !== mouthKey) {
      h.mouth.innerHTML = buildMouthPaths(mouth, emotion, h.palette.outline);
      h._lastMouthKey = mouthKey;
    }

    let prop = s.prop || "auto";
    if (prop === "auto") {
      prop = emotion === "surprised" ? "question" : emotion === "afraid" ? "exclaim" : (emotion === "happy" && gesture === "cheer") ? "check" : "none";
    }
    if (h._lastPropKey !== prop) {
      h.prop.innerHTML = buildPropMarkup(prop, h.palette.accent, h.palette.outline);
      h._lastPropKey = prop;
    }
    h.prop.setAttribute("transform", `translate(0,${(Math.sin(t * 4.5) * 4).toFixed(1)})`);
  }

  function previewMouthAt(t, active) {
    if (!active) return 0;
    const v = Math.abs(Math.sin(t * 14.3) * 0.6 + Math.sin(t * 23.7 + 1.1) * 0.4);
    if (v < 0.22) return 0;
    if (v < 0.48) return 1;
    if (v < 0.78) return 2;
    return 3;
  }

  global.DDCharacterRig = { mount, setState, previewMouthAt };
})(window);
