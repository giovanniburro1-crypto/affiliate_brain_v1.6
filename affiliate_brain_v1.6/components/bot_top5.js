// Bot TOP-5 Analysis Functions

async function loadBotTop5(periodDays = 7) {
    try {
        const res = await fetch(`/api/bot-top5?period_days=${periodDays}`);
        const data = await res.json();
        if (data.status === 'success' && data.data) {
            renderBotTop5(data.data);
        }
    } catch (e) { 
        console.error('Error loading bot top5:', e); 
    }
}

function renderBotTop5(campaigns) {
    const container = document.getElementById('botTop5Container');
    if (!campaigns || campaigns.length === 0) {
        container.innerHTML = '<div style="color: #a1a1aa; padding: 20px;">No campaigns found</div>';
        return;
    }
    
    const html = campaigns.map(c => {
        const verdictColors = {
            'SCALE': { bg: '#064e3b', text: '#86efac' },
            'CONTINUE': { bg: '#1e3a5f', text: '#7dd3fc' },
            'OPTIMIZE': { bg: '#5a4a1e', text: '#fbbf24' },
            'HOLD': { bg: '#4a3a1e', text: '#ff9800' },
            'STOP': { bg: '#5a1e1e', text: '#f44336' },
            'TEST': { bg: '#4a1e5a', text: '#9c27b0' }
        };
        const vColor = verdictColors[c.verdict] || { bg: '#27272a', text: '#a1a1aa' };
        const roiColor = c.roi >= 0 ? '#86efac' : '#f44336';
        
        return `<div data-campaign-id="${c.campaign_id}" data-campaign-name="${c.campaign}" style="background: #1a1a1e; border: 1px solid #27272a; border-radius: 8px; padding: 15px;">
            <div style="display: flex; justify-content: space-between; margin-bottom: 12px;">
                <div>
                    <div style="font-size: 12px; color: #a1a1aa;">#${c.rank}</div>
                    <div style="font-size: 13px; font-weight: 600; color: #fafafa;">${c.campaign.substring(0, 40)}</div>
                </div>
                <div style="background: ${vColor.bg}; color: ${vColor.text}; padding: 4px 10px; border-radius: 4px; font-size: 11px; font-weight: 600;">${c.verdict}</div>
            </div>
            <div style="font-size: 14px; font-weight: 700; color: ${roiColor};">ROI: ${c.roi.toFixed(1)}%</div>
            <div style="font-size: 14px; font-weight: 700; color: #3b82f6;">Score: ${c.bot_score.toFixed(1)}</div>
            <div style="margin-top: 8px; font-size: 12px; color: #a1a1aa;">Profit: $${c.profit.toFixed(2)}</div>
        </div>`;
    }).join('');
    
    container.innerHTML = html;
}
