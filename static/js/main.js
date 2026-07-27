// General helper functions for EduPlatform UI

// Modal Controls
let currentVideoInterval = null;

function openCourseModal(courseId, title, description, price, isFree, isPurchased, videoUrl, userBalance, userRole) {
    const overlay = document.getElementById('course-modal');
    const content = document.getElementById('modal-body-content');
    if (!overlay || !content) return;

    let innerHTML = `
        <h2 style="margin-bottom: 1rem;">${title}</h2>
        <p style="margin-bottom: 1.5rem; color: var(--text-secondary);">${description}</p>
    `;

    const isLocked = !isFree && !isPurchased;

    if (isLocked) {
        // Locked video content
        innerHTML += `
            <div class="video-player-container">
                <div class="video-lock-screen">
                    <div class="lock-icon">🔒</div>
                    <h3>Ushbu kurs yopiq (pullik)</h3>
                    <p>Kursni tomosha qilish uchun sotib oling. Narxi: <strong style="color: #ef4444;">${price} so'm</strong></p>
                </div>
            </div>
            <div style="margin-top: 1.5rem; display: flex; justify-content: flex-end; gap: 1rem; align-items: center;">
                <span style="color: var(--text-secondary); font-size: 0.9rem;">
                    Sizning balansingiz: <strong style="color: #10b981;">${userBalance} so'm</strong>
                </span>
        `;
        
        if (userRole === 'student') {
            if (userBalance >= price) {
                innerHTML += `
                    <button class="btn btn-success" onclick="purchaseCourse(${courseId})">
                        🛒 Kursni sotib olish (${price} so'm)
                    </button>
                `;
            } else {
                innerHTML += `
                    <a href="/profile" class="btn btn-danger">
                        ❌ Mablag' yetarli emas (Hisobni to'ldirish)
                    </a>
                `;
            }
        } else if (!userRole) {
            innerHTML += `
                <a href="/login" class="btn btn-primary">
                    🔑 Tizimga kiring
                </a>
            `;
        } else {
            innerHTML += `
                <span style="color: #ef4444; font-weight: 600; font-size: 0.9rem;">
                    Faqat o'quvchilar kurs sotib olishi mumkin!
                </span>
            `;
        }
        
        innerHTML += `</div>`;
    } else {
        // Unlocked or Free video content
        innerHTML += `
            <div class="video-player-container">
                <div class="simulated-video" id="simulated-video">
                    <div style="flex-grow: 1; display: flex; align-items: center; justify-content: center; position: relative;">
                        <div id="video-play-btn" style="font-size: 4rem; cursor: pointer; color: rgba(255,255,255,0.8); transition: var(--transition-smooth);" onclick="toggleSimulatedPlay()">▶️</div>
                        <div id="video-status" style="position: absolute; bottom: 1rem; left: 1rem; background: rgba(0,0,0,0.6); padding: 0.25rem 0.5rem; border-radius: 4px; font-size: 0.8rem; display: none;">Videoni yuklanmoqda...</div>
                    </div>
                    <div class="video-progress-bar">
                        <div class="video-progress-fill" id="video-progress" style="width: 0%;"></div>
                    </div>
                    <div class="video-controls">
                        <span id="video-play-state" style="cursor: pointer;" onclick="toggleSimulatedPlay()">PAUSE</span>
                        <span id="video-time">0:00 / 0:15</span>
                    </div>
                </div>
            </div>
            <div style="margin-top: 1.5rem; display: flex; justify-content: space-between; align-items: center;">
                <span class="badge badge-success">🔓 Ochiq video</span>
                <span style="color: var(--text-muted); font-size: 0.85rem;">Video manbasi: ${videoUrl}</span>
            </div>
        `;
    }

    content.innerHTML = innerHTML;
    overlay.classList.add('active');
}

function closeCourseModal() {
    const overlay = document.getElementById('course-modal');
    if (overlay) {
        overlay.classList.remove('active');
    }
    // Clear simulated play loops
    if (currentVideoInterval) {
        clearInterval(currentVideoInterval);
        currentVideoInterval = null;
    }
}

// Simulated Video Play logic
let isPlaying = false;
let videoDuration = 15; // 15 seconds simulation
let videoCurrentTime = 0;

function toggleSimulatedPlay() {
    const playBtn = document.getElementById('video-play-btn');
    const playState = document.getElementById('video-play-state');
    const progressFill = document.getElementById('video-progress');
    const timeText = document.getElementById('video-time');
    
    if (!playState) return;

    if (isPlaying) {
        isPlaying = false;
        playBtn.style.display = 'block';
        playState.textContent = 'PLAY';
        if (currentVideoInterval) {
            clearInterval(currentVideoInterval);
            currentVideoInterval = null;
        }
    } else {
        isPlaying = true;
        playBtn.style.display = 'none';
        playState.textContent = 'PAUSE';
        
        currentVideoInterval = setInterval(() => {
            if (videoCurrentTime >= videoDuration) {
                videoCurrentTime = 0;
            }
            videoCurrentTime += 1;
            const pct = (videoCurrentTime / videoDuration) * 100;
            if (progressFill) progressFill.style.width = `${pct}%`;
            
            const curMin = Math.floor(videoCurrentTime / 60);
            const curSec = String(videoCurrentTime % 60).padStart(2, '0');
            const durMin = Math.floor(videoDuration / 60);
            const durSec = String(videoDuration % 60).padStart(2, '0');
            if (timeText) timeText.textContent = `${curMin}:${curSec} / ${durMin}:${durSec}`;
        }, 1000);
    }
}

// Purchase course asynchronously
async function purchaseCourse(courseId) {
    if (!confirm("Ushbu kursni sotib olishni tasdiqlaysizmi?")) return;
    
    try {
        const response = await fetch(`/api/courses/${courseId}/purchase`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        
        const data = await response.json();
        if (response.ok) {
            alert("Kurs muvaffaqiyatli sotib olindi!");
            location.reload();
        } else {
            alert("Xatolik: " + (data.detail || "Kursni sotib olib bo'lmadi"));
        }
    } catch (err) {
        console.error(err);
        alert("Server bilan aloqa bog'lab bo'lmadi.");
    }
}

// Tab Switching Helper
function initTabs() {
    const tabButtons = document.querySelectorAll('.tab-btn');
    tabButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const container = btn.closest('.tabs-container') || document;
            const tabGroupId = btn.getAttribute('data-tab-group');
            const targetId = btn.getAttribute('data-tab-target');
            
            // Deactivate other buttons in group
            container.querySelectorAll(`.tab-btn[data-tab-group="${tabGroupId}"]`).forEach(b => b.classList.remove('active'));
            // Hide other panes in group
            container.querySelectorAll(`.tab-pane[data-tab-group="${tabGroupId}"]`).forEach(p => p.classList.remove('active'));
            
            // Activate current
            btn.classList.add('active');
            const targetPane = container.querySelector(`#${targetId}`);
            if (targetPane) targetPane.classList.add('active');
        });
    });
}

document.addEventListener('DOMContentLoaded', () => {
    initTabs();
    
    // Close modal on escape key
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            closeCourseModal();
        }
    });
    
    // Close modal on click outside content
    const modal = document.getElementById('course-modal');
    if (modal) {
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                closeCourseModal();
            }
        });
    }
});
