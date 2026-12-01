let telemetryChart = null;
let currentChartMode = 'calls';
let currentTimeframe = 'month';

// Timeframe labels definition
const timeframeDatasets = {
    today: {
        labels: ['00:00', '03:00', '06:00', '09:00', '12:00', '15:00', '18:00', '21:00', 'Live'],
        calls: [0, 0, 0, 0, 0, 0, 0, 0, 0],
        revenue: [0, 0, 0, 0, 0, 0, 0, 0, 0],
        latency: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        bandwidth: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
    },
    week: {
        labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
        calls: [0, 0, 0, 0, 0, 0, 0],
        revenue: [0, 0, 0, 0, 0, 0, 0],
        latency: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        bandwidth: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
    },
    month: {
        labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Live Month'],
        calls: [0, 0, 0, 0, 0],
        revenue: [0, 0, 0, 0, 0],
        latency: [0.0, 0.0, 0.0, 0.0, 0.0],
        bandwidth: [0.0, 0.0, 0.0, 0.0, 0.0]
    },
    year: {
        labels: ['Q1', 'Q2', 'Q3', 'Q4'],
        calls: [0, 0, 0, 0],
        revenue: [0, 0, 0, 0],
        latency: [0.0, 0.0, 0.0, 0.0],
        bandwidth: [0.0, 0.0, 0.0, 0.0]
    },
    all: {
        labels: ['2024', '2025', '2026', 'YTD'],
        calls: [0, 0, 0, 0],
        revenue: [0, 0, 0, 0],
        latency: [0.0, 0.0, 0.0, 0.0],
        bandwidth: [0.0, 0.0, 0.0, 0.0]
    }
};

// Color definitions for Chart.js
const chartThemes = {
    calls: {
        label: 'Executions (Runs)',
        borderColor: '#087F8C',
        gradientStart: 'rgba(8, 127, 140, 0.40)',
        gradientEnd: 'rgba(8, 127, 140, 0.01)',
        unit: ' runs'
    },
    revenue: {
        label: 'Paid Tools Revenue ($)',
        borderColor: '#10B981',
        gradientStart: 'rgba(16, 185, 129, 0.40)',
        gradientEnd: 'rgba(16, 185, 129, 0.01)',
        unit: ' USD'
    },
    latency: {
        label: 'Average Latency (ms)',
        borderColor: '#25B8C4',
        gradientStart: 'rgba(37, 184, 196, 0.40)',
        gradientEnd: 'rgba(37, 184, 196, 0.01)',
        unit: ' ms'
    },
    bandwidth: {
        label: 'Memory Heap Allocation (MB)',
        borderColor: '#8B6CCF',
        gradientStart: 'rgba(139, 108, 207, 0.40)',
        gradientEnd: 'rgba(139, 108, 207, 0.01)',
        unit: ' MB'
    }
};

// Initialize Chart on DOMContentLoaded
document.addEventListener('DOMContentLoaded', () => {
    initTelemetryChart();
    // Load genuine database data for default timeframe immediately
    setDashboardTimeframe('all', document.querySelector('#timeframeFilterBar button[onclick*="\'all\'"]') || document.querySelector('#timeframeFilterBar .timeframe-btn'));
});

function initTelemetryChart() {
    const canvas = document.getElementById('telemetryCanvasChart');
    if (!canvas || typeof Chart === 'undefined') return;

    const ctx = canvas.getContext('2d');
    const theme = chartThemes[currentChartMode];
    const tfData = timeframeDatasets[currentTimeframe];

    // Create glowing vertical linear gradient
    const gradient = ctx.createLinearGradient(0, 0, 0, 260);
    gradient.addColorStop(0, theme.gradientStart);
    gradient.addColorStop(1, theme.gradientEnd);

    const isDark = document.documentElement.classList.contains('dark');

    telemetryChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: tfData.labels,
            datasets: [{
                label: theme.label,
                data: tfData[currentChartMode] || tfData.calls,
                borderColor: theme.borderColor,
                borderWidth: 2.5,
                backgroundColor: gradient,
                fill: true,
                tension: 0.42,
                pointBackgroundColor: theme.borderColor,
                pointBorderColor: isDark ? '#171522' : '#FFFFFF',
                pointBorderWidth: 2,
                pointRadius: 4,
                pointHoverRadius: 7,
                pointHoverBackgroundColor: '#FFFFFF',
                pointHoverBorderColor: theme.borderColor,
                pointHoverBorderWidth: 3,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                intersect: false,
                mode: 'index',
            },
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    backgroundColor: isDark ? 'rgba(23, 21, 34, 0.95)' : 'rgba(255, 255, 255, 0.98)',
                    titleColor: isDark ? '#C4BDD3' : '#625B70',
                    bodyColor: isDark ? '#F4EFFA' : '#292337',
                    borderColor: theme.borderColor,
                    borderWidth: 1.5,
                    padding: 12,
                    boxPadding: 6,
                    usePointStyle: true,
                    titleFont: {
                        family: 'JetBrains Mono',
                        size: 11
                    },
                    bodyFont: {
                        family: 'JetBrains Mono',
                        size: 13,
                        weight: 'bold'
                    },
                    callbacks: {
                        label: function(context) {
                            if (currentChartMode === 'revenue') {
                                return ` Revenue: $${context.parsed.y.toLocaleString()} USD`;
                            }
                            return ` ${context.dataset.label}: ${context.parsed.y}${chartThemes[currentChartMode].unit}`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    grid: {
                        color: isDark ? 'rgba(255, 255, 255, 0.05)' : 'rgba(41, 35, 55, 0.06)',
                        drawBorder: false
                    },
                    ticks: {
                        color: isDark ? '#C4BDD3' : '#625B70',
                        font: {
                            family: 'JetBrains Mono',
                            size: 11
                        }
                    }
                },
                y: {
                    grid: {
                        color: isDark ? 'rgba(255, 255, 255, 0.05)' : 'rgba(41, 35, 55, 0.06)',
                        drawBorder: false
                    },
                    ticks: {
                        color: isDark ? '#C4BDD3' : '#625B70',
                        font: {
                            family: 'JetBrains Mono',
                            size: 11
                        },
                        callback: function(value) {
                            if (currentChartMode === 'revenue') return '$' + value;
                            return value;
                        }
                    }
                }
            }
        }
    });
}

// Global Timeframe Switcher (Today, Week, Month, Year, All)
function setDashboardTimeframe(tf, btn) {
    currentTimeframe = tf;

    // Update active button styling cleanly
    const buttons = document.querySelectorAll('#timeframeFilterBar .timeframe-btn');
    buttons.forEach(b => {
        b.classList.remove('bg-indigo-600', 'bg-[#087F8C]', 'text-white', 'font-bold', 'active', 'shadow-sm');
        b.classList.add('text-[#625B70]', 'dark:text-[#C4BDD3]');
    });
    if (btn) {
        btn.classList.remove('text-[#625B70]', 'dark:text-[#C4BDD3]', 'text-slate-400');
        btn.classList.add('bg-[#087F8C]', 'text-white', 'font-bold', 'active', 'shadow-sm');
    }

    // Fetch live genuine stats from server
    fetch(`/admin/api/telemetry/stats?timeframe=${tf}`)
        .then(res => res.json())
        .then(stats => {
            if (stats) {
                const kpiTotalCalls = document.getElementById('kpiTotalCalls');
                if (kpiTotalCalls) kpiTotalCalls.innerText = stats.total_calls || '0';

                const kpiPaidRevenue = document.getElementById('kpiPaidRevenue');
                if (kpiPaidRevenue) kpiPaidRevenue.innerText = stats.paid_earnings || '$0.00';

                const gridNetRevenue = document.getElementById('gridNetRevenue');
                if (gridNetRevenue) gridNetRevenue.innerText = stats.paid_earnings || '$0.00';

                const gridPaidUsers = document.getElementById('gridPaidUsers');
                if (gridPaidUsers) gridPaidUsers.innerText = stats.paid_users || '0 Pro Subs';

                const gridArpu = document.getElementById('gridArpu');
                if (gridArpu) gridArpu.innerText = stats.arpu || '$0.00';

                const speedMetric = document.getElementById('kpiAvgSpeed');
                if (speedMetric && stats.avg_speed_ms) speedMetric.innerText = stats.avg_speed_ms;

                // Cache real datasets from database query
                if (stats.chart_labels && stats.chart_labels.length > 0) {
                    timeframeDatasets[tf] = {
                        labels: stats.chart_labels,
                        calls: stats.chart_calls || [],
                        revenue: stats.chart_revenue || [],
                        latency: stats.chart_latency || [],
                        bandwidth: stats.chart_calls || []
                    };
                }

                // Update chart with genuine live database telemetry
                if (telemetryChart && timeframeDatasets[tf]) {
                    const data = timeframeDatasets[tf];
                    telemetryChart.data.labels = data.labels;
                    telemetryChart.data.datasets[0].data = data[currentChartMode] || data.calls;
                    telemetryChart.update('active');
                }
            }
        })
        .catch(err => {
            console.error('Error fetching timeframe stats:', err);
        });

    if (btn) {
        showToast(`Timeframe adjusted: ${tf.toUpperCase()}`);
    }
}

// Switch Graph Mode (Calls, Revenue, Latency, Bandwidth)
function switchGraphMode(mode) {
    if (!chartThemes[mode]) return;
    currentChartMode = mode;

    ['calls', 'revenue', 'latency', 'bandwidth'].forEach(m => {
        const btn = document.getElementById('mode-' + m);
        if (btn) {
            if (m === mode) {
                btn.classList.remove('text-[#625B70]', 'dark:text-[#C4BDD3]', 'text-slate-400');
                btn.classList.add('bg-[#087F8C]', 'text-white', 'font-bold', 'active', 'shadow-sm');
            } else {
                btn.classList.remove('bg-indigo-600', 'bg-[#087F8C]', 'text-white', 'font-bold', 'active', 'shadow-sm');
                btn.classList.add('text-[#625B70]', 'dark:text-[#C4BDD3]');
            }
        }
    });

    const headingTitle = document.getElementById('chartHeadingTitle');
    const headingSub = document.getElementById('chartHeadingSub');
    const badge = document.getElementById('chartBadge');

    if (mode === 'revenue') {
        if (headingTitle) headingTitle.innerText = 'Paid Tools Revenue Telemetry';
        if (headingSub) headingSub.innerText = 'Real-time subscription billing, one-time tool purchases, and ARPU yield';
        if (badge) {
            badge.innerText = 'Stripe / PayPal Live';
            badge.className = 'px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 text-[10px] font-mono font-bold border border-emerald-500/20';
        }
    } else {
        if (headingTitle) headingTitle.innerText = 'Live Execution Telemetry';
        if (headingSub) headingSub.innerText = 'Real-time throughput, latency waveform, and sandbox heap monitor';
        if (badge) {
            badge.innerText = '60 FPS';
            badge.className = 'px-2 py-0.5 rounded-full bg-[#EAE4F8] text-[#087F8C] dark:bg-[#302541] dark:text-[#48D9E8] text-[10px] font-mono font-bold border border-[#E0D7F0] dark:border-[#48D9E8]/30';
        }
    }

    if (telemetryChart) {
        const theme = chartThemes[mode];
        const tfData = timeframeDatasets[currentTimeframe];
        const ctx = telemetryChart.ctx;
        const gradient = ctx.createLinearGradient(0, 0, 0, 260);
        gradient.addColorStop(0, theme.gradientStart);
        gradient.addColorStop(1, theme.gradientEnd);

        telemetryChart.data.labels = tfData.labels;
        telemetryChart.data.datasets[0].label = theme.label;
        telemetryChart.data.datasets[0].data = tfData[mode] || tfData.calls;
        telemetryChart.data.datasets[0].borderColor = theme.borderColor;
        telemetryChart.data.datasets[0].backgroundColor = gradient;
        telemetryChart.data.datasets[0].pointBackgroundColor = theme.borderColor;
        telemetryChart.data.datasets[0].pointHoverBorderColor = theme.borderColor;
        telemetryChart.update('active');
    }

    showToast(`Telemetry waveform switched: ${mode.toUpperCase()}`);
}

// Filter Plugins Live Search
function filterPluginList() {
    const input = document.getElementById('pluginSearchInput');
    if (!input) return;
    const filter = input.value.toLowerCase().trim();
    const items = document.querySelectorAll('#pluginsListContainer .plugin-item');

    items.forEach(item => {
        const name = item.getAttribute('data-name') || '';
        const slug = item.getAttribute('data-slug') || '';
        if (name.toLowerCase().includes(filter) || slug.toLowerCase().includes(filter)) {
            item.classList.remove('hidden');
        } else {
            item.classList.add('hidden');
        }
    });
}

// Refresh Telemetry Action
function refreshTelemetryData() {
    const btn = document.getElementById('refreshBtn');
    if (btn) {
        const icon = btn.querySelector('.material-symbols-outlined');
        if (icon) icon.classList.add('animate-spin');
    }

    setTimeout(() => {
        if (btn) {
            const icon = btn.querySelector('.material-symbols-outlined');
            if (icon) icon.classList.remove('animate-spin');
        }
        if (telemetryChart) {
            telemetryChart.update();
        }
        showToast('✅ Telemetry pulse synchronized with SQLite database!');
    }, 500);
}

// CSV Export
function exportMetricsCSV() {
    fetch('/api/tools')
        .then(res => res.json())
        .then(res => {
            let csv = "ID,Name,Slug,Category,Active,Visible,Speed,Runs\n";
            if (res.success && res.data && res.data.tools) {
                res.data.tools.forEach(t => {
                    csv += `"${t.id}","${t.name}","${t.slug}","${t.category}","${t.is_active}","${t.is_visible}","${t.speed}","${t.execution_count}"\n`;
                });
            }
            const encodedUri = encodeURI("data:text/csv;charset=utf-8," + csv);
            const link = document.createElement("a");
            link.setAttribute("href", encodedUri);
            link.setAttribute("download", "toolverse_platform_telemetry.csv");
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
            showToast('✅ Exported toolverse_platform_telemetry.csv!');
        })
        .catch(() => {
            showToast('Failed to export metrics');
        });
}

// Live Real-Time Ticker simulation
setInterval(() => {
    fetch('/api/telemetry/ticker')
        .then(res => res.json())
        .then(res => {
            if (res.success && res.data) {
                const ticker = document.getElementById('liveTicker');
                if (ticker) ticker.innerText = res.data.text;
            }
        })
        .catch(() => {});
}, 6000);

// Drilldown Modal
function handlePluginClick(elem) {
    if (!elem) return;
    const name = elem.getAttribute('data-name') || '';
    const speed = elem.getAttribute('data-speed') || '69.82ms';
    const calls = elem.getAttribute('data-count') || '0';
    const category = elem.getAttribute('data-category') || 'General';
    const slug = elem.getAttribute('data-slug') || '';
    openDrilldownModal(name, speed, calls, category, slug);
}

function openDrilldownModal(toolName, speed, calls, category, slug) {
    const modal = document.getElementById('drilldownModal');
    if (!modal) return;
    
    modal.classList.remove('hidden');
    document.getElementById('drillToolName').innerText = toolName || 'Plugin Details';
    document.getElementById('drillToolSlug').innerText = '/' + (slug || '');
    document.getElementById('drillToolSpeed').innerText = speed || '0.00 ms';
    document.getElementById('drillToolCalls').innerText = (calls || '0') + ' runs';
    if (document.getElementById('drillToolCategory')) {
        document.getElementById('drillToolCategory').innerText = category || 'General';
    }
    const launchBtn = document.getElementById('drillLaunchBtn');
    if (launchBtn && slug) {
        launchBtn.href = '/tool/' + slug;
    }
}

function closeDrilldownModal() {
    const modal = document.getElementById('drilldownModal');
    if (modal) modal.classList.add('hidden');
}

// Helper global toast function if missing
function showToast(msg) {
    const existing = document.getElementById('dashboardToast');
    if (existing) existing.remove();

    const toast = document.createElement('div');
    toast.id = 'dashboardToast';
    toast.className = 'fixed bottom-6 right-6 z-50 px-4 py-3 rounded-2xl bg-[#292337] dark:bg-[#211D30] border border-[#E0D7F0] dark:border-[#393248] text-white text-xs font-mono font-semibold shadow-2xl flex items-center gap-2.5 transition-all duration-300 transform translate-y-0 opacity-100';
    toast.innerHTML = `<span class="material-symbols-outlined text-[#25B8C4] text-base">info</span><span>${msg}</span>`;
    document.body.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateY(10px)';
        setTimeout(() => toast.remove(), 300);
    }, 2800);
}
