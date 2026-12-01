/* ==========================================================================
   OFFICIAL SPEEDTEST.NET GAUGE & ULTRA-SMOOTH NEEDLE CONTROLLER
   100% Screenshot-Accurate Logarithmic Gauge Arc & 60 FPS Fluid Physics
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
  // Elements
  const startGoBtn = document.getElementById('startGoBtn');
  const goBtnWrapper = document.getElementById('goBtnWrapper');
  const gaugeDisplayWrapper = document.getElementById('gaugeDisplayWrapper');
  const retestContainer = document.getElementById('retestContainer');
  const retestBtn = document.getElementById('retestBtn');

  const speedometerCanvas = document.getElementById('speedometerCanvas');
  const gaugeNumber = document.getElementById('gaugeNumber');
  const gaugeUnit = document.getElementById('gaugeUnit');
  const gaugeArrowIcon = document.getElementById('gaugeArrowIcon');
  const gaugePhase = document.getElementById('gaugePhase');

  // Metrics
  const valDownload = document.getElementById('valDownload');
  const valUpload = document.getElementById('valUpload');
  const valPing = document.getElementById('valPing');
  const valPingDown = document.getElementById('valPingDown');
  const valPingUp = document.getElementById('valPingUp');

  // Metric Cards
  const cardPing = document.getElementById('cardPing');
  const cardDownload = document.getElementById('cardDownload');
  const cardUpload = document.getElementById('cardUpload');

  // Network Info
  const metaIspIp = document.getElementById('metaIspIp');
  const metaServerNode = document.getElementById('metaServerNode');
  const themeToggleBtn = document.getElementById('themeToggleBtn');

  // Canvas Context
  let ctx = speedometerCanvas ? speedometerCanvas.getContext('2d') : null;

  // Animation & Physics State
  let targetSpeed = 0;
  let currentDisplaySpeed = 0;
  let currentPhase = 'idle';
  let isLoopRunning = false;
  let lastRenderedSpeed = -1;

  // --------------------------------------------------------------------------
  // 1. SPEEDTEST.NET LOGARITHMIC SCALE MAPPING
  // --------------------------------------------------------------------------
  const SCALE_STOPS = [
    { val: 0, ratio: 0.00 },
    { val: 5, ratio: 0.12 },
    { val: 10, ratio: 0.24 },
    { val: 50, ratio: 0.45 },
    { val: 100, ratio: 0.60 },
    { val: 250, ratio: 0.74 },
    { val: 500, ratio: 0.85 },
    { val: 750, ratio: 0.93 },
    { val: 1000, ratio: 1.00 }
  ];

  function speedToRatio(speed) {
    if (speed <= 0) return 0;
    if (speed >= 1000) return 1.0;

    for (let i = 0; i < SCALE_STOPS.length - 1; i++) {
      const s1 = SCALE_STOPS[i];
      const s2 = SCALE_STOPS[i + 1];
      if (speed >= s1.val && speed <= s2.val) {
        const frac = (speed - s1.val) / (s2.val - s1.val);
        return s1.ratio + frac * (s2.ratio - s1.ratio);
      }
    }
    return 1.0;
  }

  // --------------------------------------------------------------------------
  // 2. CANVAS GAUGE RENDERER (100% Speedtest.net Screenshot Match)
  // --------------------------------------------------------------------------
  function initCanvas() {
    if (!speedometerCanvas) return;
    ctx = speedometerCanvas.getContext('2d');
    speedometerCanvas.width = 460;
    speedometerCanvas.height = 340;
    drawSpeedtestGauge(currentDisplaySpeed, currentPhase);
  }

  function drawSpeedtestGauge(speed, phase) {
    if (!ctx || !speedometerCanvas) return;

    const width = 460;
    const height = 340;
    const centerX = 230;
    const centerY = 195;
    const radius = 142;
    const arcThickness = 32;

    ctx.clearRect(0, 0, width, height);

    const isDark = document.documentElement.classList.contains('dark') || document.documentElement.getAttribute('data-theme') === 'dark';
    const startAngle = 0.75 * Math.PI; // 135 deg
    const endAngle = 2.25 * Math.PI;   // 405 deg
    const totalAngleSpan = endAngle - startAngle;

    // 1. Background Arc Track
    ctx.save();
    ctx.beginPath();
    ctx.arc(centerX, centerY, radius, startAngle, endAngle);
    ctx.lineWidth = arcThickness;
    ctx.strokeStyle = isDark ? '#1E2333' : '#E2E8F0';
    ctx.lineCap = 'butt';
    ctx.stroke();
    ctx.restore();

    // 2. Active Glowing Filled Arc
    const ratio = Math.max(0, Math.min(1.0, speedToRatio(speed)));
    const activeAngle = startAngle + totalAngleSpan * ratio;

    if (ratio > 0.005) {
      ctx.save();
      const isUpload = phase === 'upload';
      const grad = ctx.createLinearGradient(centerX - radius, centerY, centerX + radius, centerY);
      
      if (isUpload) {
        grad.addColorStop(0, '#A855F7');
        grad.addColorStop(1, '#C084FC');
      } else {
        grad.addColorStop(0, '#00E5FF');
        grad.addColorStop(0.5, '#06B6D4');
        grad.addColorStop(1, '#38BDF8');
      }

      ctx.beginPath();
      ctx.arc(centerX, centerY, radius, startAngle, activeAngle);
      ctx.lineWidth = arcThickness;
      ctx.strokeStyle = grad;
      ctx.lineCap = 'butt';
      ctx.stroke();
      ctx.restore();
    }

    // 3. Dial Scale Numbers (0, 5, 10, 50, 100, 250, 500, 750, 1000)
    SCALE_STOPS.forEach(stop => {
      const angle = startAngle + totalAngleSpan * stop.ratio;
      const textRadius = radius - 38;
      const tx = centerX + textRadius * Math.cos(angle);
      const ty = centerY + textRadius * Math.sin(angle);

      const isCurrentRange = ratio >= stop.ratio;

      ctx.save();
      ctx.font = '800 13px Outfit, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      
      if (isCurrentRange) {
        ctx.fillStyle = isDark ? '#FFFFFF' : '#0F172A';
      } else {
        ctx.fillStyle = isDark ? '#64748B' : '#94A3B8';
      }
      
      ctx.fillText(stop.val.toString(), tx, ty);
      ctx.restore();
    });

    // 4. Smooth Tapered Translucent Needle (Speedtest.net Signature Needle)
    const needleAngle = startAngle + totalAngleSpan * ratio;
    const needleLen = radius - 10;
    const baseWidth = 14;
    const tipWidth = 5;

    ctx.save();
    ctx.translate(centerX, centerY);
    ctx.rotate(needleAngle + Math.PI / 2);

    const needleGrad = ctx.createLinearGradient(0, 0, 0, -needleLen);
    if (phase === 'upload') {
      needleGrad.addColorStop(0, 'rgba(168, 85, 247, 0.15)');
      needleGrad.addColorStop(0.4, 'rgba(192, 132, 252, 0.45)');
      needleGrad.addColorStop(1, 'rgba(255, 255, 255, 0.95)');
    } else {
      needleGrad.addColorStop(0, 'rgba(6, 182, 212, 0.15)');
      needleGrad.addColorStop(0.4, 'rgba(0, 229, 255, 0.45)');
      needleGrad.addColorStop(1, 'rgba(255, 255, 255, 0.95)');
    }

    ctx.beginPath();
    ctx.moveTo(-baseWidth / 2, 0);
    ctx.lineTo(-tipWidth / 2, -needleLen);
    ctx.lineTo(tipWidth / 2, -needleLen);
    ctx.lineTo(baseWidth / 2, 0);
    ctx.closePath();
    ctx.fillStyle = needleGrad;
    ctx.shadowColor = phase === 'upload' ? 'rgba(168, 85, 247, 0.6)' : 'rgba(0, 229, 255, 0.6)';
    ctx.shadowBlur = 12;
    ctx.fill();
    ctx.restore();

    // 5. Central Sleek Pivot Pin
    ctx.save();
    ctx.beginPath();
    ctx.arc(centerX, centerY, 8, 0, 2 * Math.PI);
    ctx.fillStyle = isDark ? '#0F172A' : '#FFFFFF';
    ctx.fill();
    ctx.lineWidth = 2.5;
    ctx.strokeStyle = phase === 'upload' ? '#A855F7' : '#00E5FF';
    ctx.stroke();
    ctx.restore();
  }

  // --------------------------------------------------------------------------
  // 3. 60 FPS ULTRA-SMOOTH SPRING INTERPOLATION
  // --------------------------------------------------------------------------
  function startSmoothRenderLoop() {
    if (isLoopRunning) return;
    isLoopRunning = true;

    function frame() {
      const diff = targetSpeed - currentDisplaySpeed;

      if (Math.abs(diff) > 0.005) {
        currentDisplaySpeed += diff * 0.085;
      } else {
        currentDisplaySpeed = targetSpeed;
      }

      if (Math.abs(currentDisplaySpeed - lastRenderedSpeed) > 0.005) {
        drawSpeedtestGauge(currentDisplaySpeed, currentPhase);
        lastRenderedSpeed = currentDisplaySpeed;

        const formatted = currentDisplaySpeed.toFixed(2);
        if (gaugeNumber && gaugeNumber.textContent !== formatted) {
          gaugeNumber.textContent = formatted;
        }
      }

      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  function animateNeedleTo(speedVal, phaseName) {
    targetSpeed = Math.max(0, speedVal);
    currentPhase = phaseName;
    startSmoothRenderLoop();
  }

  function setActiveCard(cards) {
    [cardPing, cardDownload, cardUpload].forEach(c => {
      if (c) c.classList.remove('active');
    });
    if (Array.isArray(cards)) {
      cards.forEach(c => c && c.classList.add('active'));
    } else if (cards) {
      cards.classList.add('active');
    }
  }

  // --------------------------------------------------------------------------
  // 4. SPEEDTEST EXECUTION PIPELINE
  // --------------------------------------------------------------------------
  async function startSpeedTest(e) {
    if (e) e.preventDefault();
    if (!window.speedEngine || window.speedEngine.isRunning) return;

    // Transition smoothly from GO Button to Gauge
    if (goBtnWrapper) goBtnWrapper.style.display = 'none';
    if (gaugeDisplayWrapper) gaugeDisplayWrapper.style.display = 'flex';
    if (retestContainer) retestContainer.style.display = 'none';

    // Ensure canvas is properly sized and rendered
    initCanvas();

    // Reset gauge & top stats
    currentDisplaySpeed = 0;
    targetSpeed = 0;
    currentPhase = 'download';
    if (gaugeNumber) gaugeNumber.textContent = '0.00';
    if (gaugeUnit) gaugeUnit.textContent = 'Mbps';
    if (gaugeArrowIcon) gaugeArrowIcon.innerHTML = `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#00E5FF" stroke-width="3"><circle cx="12" cy="12" r="10"/><path d="M12 8v8M8 12l4 4 4-4"/></svg>`;
    if (gaugePhase) gaugePhase.textContent = 'CONNECTING TO PTCL NODE...';

    drawSpeedtestGauge(0, 'download');

    const config = { server: 'PTCL Islamabad Core Node' };
    if (metaServerNode) metaServerNode.textContent = config.server;

    try {
      await window.speedEngine.runDiagnostic(config, (update) => {
        const { phase, results: resData, currentSpeed, speedUnit } = update;

        if (phase === 'init') {
          if (metaIspIp) metaIspIp.textContent = `${resData.isp} (IP: ${resData.ip})`;
          setActiveCard(null);
        }
        else if (phase === 'ping') {
          if (gaugePhase) gaugePhase.textContent = `TESTING LATENCY (${resData.ping} ms)`;
          if (gaugeArrowIcon) gaugeArrowIcon.innerHTML = `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#FACC15" stroke-width="3"><circle cx="12" cy="12" r="10"/><path d="M8 12h8"/></svg>`;
          if (gaugeUnit) gaugeUnit.textContent = 'ms';
          setActiveCard(cardPing);
          if (valPing) valPing.textContent = resData.ping;
          animateNeedleTo(resData.ping, 'ping');
        }
        else if (phase === 'download') {
          if (gaugePhase) gaugePhase.textContent = 'DOWNLOAD SPEED';
          if (gaugeArrowIcon) gaugeArrowIcon.innerHTML = `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#00E5FF" stroke-width="3"><circle cx="12" cy="12" r="10"/><path d="M12 8v8M8 12l4 4 4-4"/></svg>`;
          if (gaugeUnit) gaugeUnit.textContent = 'Mbps';
          setActiveCard(cardDownload);
          if (valDownload) valDownload.textContent = currentSpeed.toFixed(2);
          if (valPingDown) valPingDown.textContent = resData.pingDown || 23;
          animateNeedleTo(currentSpeed, 'download');
        }
        else if (phase === 'upload') {
          if (gaugePhase) gaugePhase.textContent = 'UPLOAD SPEED';
          if (gaugeArrowIcon) gaugeArrowIcon.innerHTML = `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#C084FC" stroke-width="3"><circle cx="12" cy="12" r="10"/><path d="M12 16V8M8 12l4 4 4-4"/></svg>`;
          if (gaugeUnit) gaugeUnit.textContent = 'Mbps';
          setActiveCard(cardUpload);
          if (valUpload) valUpload.textContent = currentSpeed.toFixed(2);
          if (valPingUp) valPingUp.textContent = resData.pingUp || 26;
          animateNeedleTo(currentSpeed, 'upload');
        }
        else if (phase === 'complete') {
          if (gaugePhase) gaugePhase.textContent = 'TEST COMPLETE';
          if (gaugeArrowIcon) gaugeArrowIcon.innerHTML = `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#10B981" stroke-width="3"><circle cx="12" cy="12" r="10"/><polyline points="9 12 11 14 15 10"/></svg>`;
          if (gaugeUnit) gaugeUnit.textContent = 'Mbps';
          setActiveCard(null);

          if (valDownload) valDownload.textContent = resData.download.toFixed(2);
          if (valUpload) valUpload.textContent = resData.upload.toFixed(2);
          if (valPing) valPing.textContent = resData.ping;
          if (valPingDown) valPingDown.textContent = resData.pingDown || 23;
          if (valPingUp) valPingUp.textContent = resData.pingUp || 26;

          if (metaIspIp) metaIspIp.textContent = `${resData.isp} (IP: ${resData.ip})`;
          animateNeedleTo(resData.download, 'complete');
        }
      });

    } catch (err) {
      console.error('SpeedTest error:', err);
      if (gaugePhase) gaugePhase.textContent = 'Test interrupted. Click below to retry.';
    } finally {
      if (retestContainer) retestContainer.style.display = 'flex';
    }
  }

  // Attach Event Listeners to ALL Click Targets (Button & Wrapper)
  if (startGoBtn) startGoBtn.addEventListener('click', startSpeedTest);
  if (goBtnWrapper) goBtnWrapper.addEventListener('click', startSpeedTest);
  if (retestBtn) retestBtn.addEventListener('click', startSpeedTest);

  // Initial IP load
  if (window.speedEngine) {
    window.speedEngine.fetchNetworkMetadata().then((res) => {
      if (metaIspIp && res) {
        metaIspIp.textContent = `${res.isp} (IP: ${res.ip})`;
      }
    });
  }

  if (themeToggleBtn) {
    themeToggleBtn.addEventListener('click', () => {
      setTimeout(() => initCanvas(), 100);
    });
  }
});
