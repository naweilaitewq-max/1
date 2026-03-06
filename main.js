// 交通事故热点分析系统 - 主JavaScript文件
// Version: 1.0.1

const API_BASE_URL = 'http://localhost:5000/api';

// 全局变量
let map = null;
let hotspots = [];
let statistics = {};
let typeChart = null;
let hourChart = null;

// 页面加载完成后执行
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

// 初始化应用
async function initializeApp() {
    try {
        // 初始化地图
        initMap();
        
        // 加载统计数据
        await loadStatistics();
        
        // 加载热点数据
        await loadHotspots();
        
        // 绑定事件
        bindEvents();
        
        // 加载图表
        loadCharts();
    } catch (error) {
        console.error('初始化失败:', error);
        showAlert('系统初始化失败', 'danger');
    }
}

// 初始化地图（使用Leaflet）
function initMap() {
    // 默认中心位置（北京天安门）
    map = L.map('map').setView([39.9042, 116.4074], 12);
    
    // 添加地图图层
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 18
    }).addTo(map);
}

// 加载统计数据
async function loadStatistics() {
    try {
        const response = await fetch(`${API_BASE_URL}/statistics`);
        const result = await response.json();
        
        if (result.success) {
            statistics = result.data;
            displayStatistics(statistics);
        }
    } catch (error) {
        console.error('加载统计数据失败:', error);
    }
}

// 显示统计数据
function displayStatistics(stats) {
    document.getElementById('total-accidents').textContent = stats.total_count || 0;
    document.getElementById('total-hotspots').textContent = stats.total_hotspots || 0;
    document.getElementById('avg-severity').textContent = (stats.avg_severity_score || 0).toFixed(2);
}

// 加载热点数据
async function loadHotspots() {
    try {
        showLoading('map-loading');
        
        const response = await fetch(`${API_BASE_URL}/hotspots`);
        const result = await response.json();
        
        if (result.success) {
            hotspots = result.data.hotspots;
            displayHotspotsOnMap(hotspots);
            displayHotspotsList(hotspots);
        }
        
        hideLoading('map-loading');
    } catch (error) {
        console.error('加载热点数据失败:', error);
        hideLoading('map-loading');
    }
}

// 在地图上显示热点
function displayHotspotsOnMap(hotspots) {
    // 清除现有标记
    map.eachLayer(layer => {
        if (layer instanceof L.Marker) {
            map.removeLayer(layer);
        }
    });
    
    // 添加热点标记
    hotspots.forEach((hotspot, index) => {
        const lat = hotspot.center_latitude;
        const lon = hotspot.center_longitude;
        
        // 创建标记
        const marker = L.marker([lat, lon], {
            icon: createHotspotIcon(hotspot.accident_count, hotspot.severity_score)
        }).addTo(map);
        
        // 添加弹窗
        const popupContent = `
            <div class="hotspot-popup">
                <h4>热点 ${index + 1}</h4>
                <p><strong>事故数量:</strong> ${hotspot.accident_count}</p>
                <p><strong>严重程度:</strong> ${(hotspot.severity_score || 0).toFixed(2)}</p>
                <p><strong>主要类型:</strong> ${hotspot.main_accident_type || '未知'}</p>
                <p><strong>主要时段:</strong> ${hotspot.main_time_period || '未知'}</p>
                <button onclick="showHotspotDetail(${hotspot.id})" class="btn btn-primary btn-sm">
                    查看详情
                </button>
            </div>
        `;
        
        marker.bindPopup(popupContent);
        
        // 添加圆形覆盖层（表示影响范围）
        if (hotspot.radius) {
            L.circle([lat, lon], {
                color: 'red',
                fillColor: '#f03',
                fillOpacity: 0.2,
                radius: hotspot.radius * 1000 // 转换为米
            }).addTo(map);
        }
    });
    
    // 调整地图视图以包含所有热点
    if (hotspots.length > 0) {
        const bounds = L.latLngBounds(
            hotspots.map(h => [h.center_latitude, h.center_longitude])
        );
        map.fitBounds(bounds, { padding: [50, 50] });
    }
}

// 创建热点图标
function createHotspotIcon(count, severity) {
    // 根据事故数量和严重程度确定颜色
    let color = '#3498db';
    if (severity > 70) {
        color = '#e74c3c';
    } else if (severity > 40) {
        color = '#f39c12';
    }
    
    return L.divIcon({
        className: 'custom-marker',
        html: `<div style="background-color: ${color}; color: white; border-radius: 50%; width: 30px; height: 30px; display: flex; align-items: center; justify-content: center; font-weight: bold; border: 2px solid white; box-shadow: 0 2px 5px rgba(0,0,0,0.3);">${count}</div>`,
        iconSize: [30, 30]
    });
}

// 显示热点列表
function displayHotspotsList(hotspots) {
    const tbody = document.querySelector('#hotspots-table tbody');
    tbody.innerHTML = '';
    
    hotspots.slice(0, 10).forEach((hotspot, index) => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${index + 1}</td>
            <td>${hotspot.accident_count}</td>
            <td>${(hotspot.severity_score || 0).toFixed(2)}</td>
            <td>${hotspot.main_accident_type || '未知'}</td>
            <td>${hotspot.main_time_period || '未知'}</td>
            <td>
                <button onclick="showHotspotDetail(${hotspot.id})" class="btn btn-primary btn-sm">
                    详情
                </button>
            </td>
        `;
        tbody.appendChild(tr);
    });
}

// 显示热点详情
async function showHotspotDetail(hotspotId) {
    try {
        const response = await fetch(`${API_BASE_URL}/hotspots/${hotspotId}`);
        const result = await response.json();
        
        if (result.success) {
            const hotspot = result.data;
            
            // 显示详情模态框或侧边栏
            const detailHtml = `
                <div class="hotspot-detail">
                    <h3>热点详情 #${hotspot.id}</h3>
                    <div class="detail-item">
                        <label>中心坐标:</label>
                        <span>(${hotspot.center_latitude.toFixed(6)}, ${hotspot.center_longitude.toFixed(6)})</span>
                    </div>
                    <div class="detail-item">
                        <label>事故数量:</label>
                        <span>${hotspot.accident_count}</span>
                    </div>
                    <div class="detail-item">
                        <label>影响半径:</label>
                        <span>${hotspot.radius || 0} km</span>
                    </div>
                    <div class="detail-item">
                        <label>严重程度评分:</label>
                        <span>${(hotspot.severity_score || 0).toFixed(2)}</span>
                    </div>
                    <div class="detail-item">
                        <label>主要事故类型:</label>
                        <span>${hotspot.main_accident_type || '未知'}</span>
                    </div>
                    <div class="detail-item">
                        <label>主要时段:</label>
                        <span>${hotspot.main_time_period || '未知'}</span>
                    </div>
                    <div class="detail-item">
                        <label>治理建议:</label>
                        <p>${hotspot.suggestions || '暂无建议'}</p>
                    </div>
                </div>
            `;
            
            showModal('热点详情', detailHtml);
        }
    } catch (error) {
        console.error('加载热点详情失败:', error);
        showAlert('加载详情失败', 'danger');
    }
}

// 绑定事件
function bindEvents() {
    // 文件上传
    const uploadBtn = document.getElementById('upload-btn');
    const fileInput = document.getElementById('file-input');
    
    if (uploadBtn && fileInput) {
        uploadBtn.addEventListener('click', () => fileInput.click());
        fileInput.addEventListener('change', handleFileUpload);
    }
    
    // 训练模型
    const trainBtn = document.getElementById('train-btn');
    if (trainBtn) {
        trainBtn.addEventListener('click', trainModel);
    }
    
    // 生成报告
    const reportBtn = document.getElementById('report-btn');
    if (reportBtn) {
        reportBtn.addEventListener('click', generateReport);
    }
    
    // 刷新数据
    const refreshBtn = document.getElementById('refresh-btn');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', refreshData);
    }
}

// 处理文件上传
async function handleFileUpload(event) {
    const file = event.target.files[0];
    if (!file) return;
    
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        showLoading('upload-loading');
        
        const response = await fetch(`${API_BASE_URL}/upload`, {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert(`上传成功！有效数据: ${result.data.valid_count} 条`, 'success');
            // 延迟刷新，避免立即重复调用
            setTimeout(() => {
                refreshData();
            }, 500);
        } else {
            showAlert(`上传失败: ${result.message}`, 'danger');
        }
        
        hideLoading('upload-loading');
    } catch (error) {
        console.error('上传失败:', error);
        showAlert('上传失败', 'danger');
        hideLoading('upload-loading');
    }
    
    // 重置文件输入
    event.target.value = '';
}

// 训练模型
async function trainModel() {
    if (!confirm('确定要开始训练聚类模型吗？')) return;
    
    try {
        showLoading('train-loading');
        
        const response = await fetch(`${API_BASE_URL}/train`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                auto_k: true
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert(`训练完成！识别出 ${result.data.n_clusters} 个热点区域`, 'success');
            // 延迟刷新，避免立即重复调用
            setTimeout(() => {
                refreshData();
            }, 500);
        } else {
            showAlert(`训练失败: ${result.message}`, 'danger');
        }
        
        hideLoading('train-loading');
    } catch (error) {
        console.error('训练失败:', error);
        showAlert('训练失败', 'danger');
        hideLoading('train-loading');
    }
}

// 生成报告
async function generateReport() {
    try {
        window.open(`${API_BASE_URL}/report`, '_blank');
        showAlert('报告生成中，请稍候...', 'info');
    } catch (error) {
        console.error('生成报告失败:', error);
        showAlert('生成报告失败', 'danger');
    }
}

// 刷新数据
async function refreshData() {
    try {
        await loadStatistics();
        await loadHotspots();
        loadCharts();
        showAlert('数据刷新成功', 'success');
    } catch (error) {
        console.error('刷新数据失败:', error);
        showAlert('刷新数据失败', 'danger');
    }
}

// 加载图表
function loadCharts() {
    // 事故类型分布图
    if (statistics.type_stats && statistics.type_stats.length > 0) {
        renderTypeChart(statistics.type_stats);
    }
    
    // 时段分布图
    if (statistics.hour_stats && statistics.hour_stats.length > 0) {
        renderHourChart(statistics.hour_stats);
    }
}

// 渲染事故类型图表
function renderTypeChart(typeStats) {
    const ctx = document.getElementById('type-chart');
    if (!ctx) return;
    
    // 销毁旧图表
    if (typeChart) {
        typeChart.destroy();
    }
    
    typeChart = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: typeStats.map(t => t.type),
            datasets: [{
                data: typeStats.map(t => t.count),
                backgroundColor: [
                    '#3498db', '#e74c3c', '#f39c12', 
                    '#27ae60', '#9b59b6', '#1abc9c'
                ]
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                title: {
                    display: true,
                    text: '事故类型分布'
                },
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

// 渲染时段分布图表
function renderHourChart(hourStats) {
    const ctx = document.getElementById('hour-chart');
    if (!ctx) return;
    
    // 销毁旧图表
    if (hourChart) {
        hourChart.destroy();
    }
    
    // 按小时排序
    hourStats.sort((a, b) => a.hour - b.hour);
    
    hourChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: hourStats.map(h => `${h.hour}:00`),
            datasets: [{
                label: '事故数量',
                data: hourStats.map(h => h.count),
                backgroundColor: '#3498db'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                title: {
                    display: true,
                    text: '事故时段分布'
                },
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        stepSize: 1
                    }
                }
            }
        }
    });
}

// 显示加载动画
function showLoading(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.style.display = 'block';
    }
}

// 隐藏加载动画
function hideLoading(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.style.display = 'none';
    }
}

// 显示提示消息
function showAlert(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type}`;
    alertDiv.innerHTML = `
        <i class="fas fa-${getAlertIcon(type)}"></i>
        <span>${message}</span>
    `;
    
    const container = document.querySelector('.container');
    container.insertBefore(alertDiv, container.firstChild);
    
    setTimeout(() => {
        alertDiv.remove();
    }, 5000);
}

// 获取提示图标
function getAlertIcon(type) {
    const icons = {
        'success': 'check-circle',
        'danger': 'exclamation-circle',
        'warning': 'exclamation-triangle',
        'info': 'info-circle'
    };
    return icons[type] || 'info-circle';
}

// 显示模态框
function showModal(title, content) {
    // 简单实现，可以使用Bootstrap Modal等
    alert(title + '\n\n' + content.replace(/<[^>]*>/g, ''));
}

