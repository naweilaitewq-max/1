// 数据管理页面 JavaScript

const API_BASE_URL = 'http://localhost:5000/api/manage';

// 全局变量
let currentPage = 1;
let totalPages = 1;
let perPage = 20;
let totalCount = 0;
let accidents = [];
let selectedIds = new Set();

// 页面加载
document.addEventListener('DOMContentLoaded', function() {
    loadAccidents();
    bindEvents();
});

// 绑定事件
function bindEvents() {
    // 全选
    document.getElementById('select-all').addEventListener('change', function() {
        const checkboxes = document.querySelectorAll('.accident-checkbox');
        checkboxes.forEach(cb => {
            cb.checked = this.checked;
            if (this.checked) {
                selectedIds.add(parseInt(cb.value));
            } else {
                selectedIds.delete(parseInt(cb.value));
            }
        });
    });
    
    // 编辑表单提交
    document.getElementById('edit-form').addEventListener('submit', function(e) {
        e.preventDefault();
        saveAccident();
    });
}

// 加载事故数据
async function loadAccidents() {
    try {
        showLoading();
        
        const response = await fetch(`${API_BASE_URL}/accidents?page=${currentPage}&per_page=${perPage}`);
        const result = await response.json();
        
        if (result.success) {
            accidents = result.data.accidents;
            totalCount = result.data.total;
            totalPages = result.data.total_pages;
            
            displayAccidents(accidents);
            updatePagination();
        } else {
            showAlert(result.message, 'danger');
        }
        
        hideLoading();
    } catch (error) {
        console.error('加载数据失败:', error);
        showAlert('加载数据失败', 'danger');
        hideLoading();
    }
}

// 显示事故数据
function displayAccidents(accidents) {
    const tbody = document.querySelector('#accidents-table tbody');
    tbody.innerHTML = '';
    
    if (accidents.length === 0) {
        tbody.innerHTML = '<tr><td colspan="12" style="text-align: center; padding: 40px;">暂无数据</td></tr>';
        return;
    }
    
    accidents.forEach(acc => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td><input type="checkbox" class="accident-checkbox checkbox" value="${acc.id}"></td>
            <td>${acc.id}</td>
            <td>${acc.accident_time || '-'}</td>
            <td>${acc.latitude?.toFixed(6) || '-'}</td>
            <td>${acc.longitude?.toFixed(6) || '-'}</td>
            <td>${acc.accident_type || '-'}</td>
            <td>${acc.severity || '-'}</td>
            <td>${acc.casualties || 0}</td>
            <td>${acc.weather_condition || '-'}</td>
            <td>${acc.road_condition || '-'}</td>
            <td>${acc.location_desc || '-'}</td>
            <td>
                <button onclick="editAccident(${acc.id})" class="btn btn-primary btn-sm">
                    <i class="fas fa-edit"></i>
                </button>
                <button onclick="deleteAccident(${acc.id})" class="btn btn-danger btn-sm">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        `;
        tbody.appendChild(tr);
    });
    
    // 绑定复选框事件
    document.querySelectorAll('.accident-checkbox').forEach(cb => {
        cb.addEventListener('change', function() {
            if (this.checked) {
                selectedIds.add(parseInt(this.value));
            } else {
                selectedIds.delete(parseInt(this.value));
            }
        });
    });
    
    // 更新总数显示
    document.getElementById('total-count').textContent = `(共 ${totalCount} 条记录)`;
}

// 更新分页
function updatePagination() {
    document.getElementById('current-page').textContent = currentPage;
    document.getElementById('total-pages').textContent = totalPages;
}

// 切换页码
function changePage(page) {
    if (page < 1 || page > totalPages) return;
    currentPage = page;
    loadAccidents();
    selectedIds.clear();
    document.getElementById('select-all').checked = false;
}

// 刷新数据
function refreshData() {
    selectedIds.clear();
    document.getElementById('select-all').checked = false;
    loadAccidents();
    showAlert('数据已刷新', 'success');
}

// 编辑事故
async function editAccident(id) {
    try {
        const response = await fetch(`${API_BASE_URL}/accidents/${id}`);
        const result = await response.json();
        
        if (result.success) {
            const acc = result.data;
            
            // 填充表单
            document.getElementById('edit-id').value = acc.id;
            document.getElementById('edit-time').value = formatDateTimeLocal(acc.accident_time);
            document.getElementById('edit-lat').value = acc.latitude;
            document.getElementById('edit-lon').value = acc.longitude;
            document.getElementById('edit-type').value = acc.accident_type || '';
            document.getElementById('edit-severity').value = acc.severity || '';
            document.getElementById('edit-casualties').value = acc.casualties || 0;
            document.getElementById('edit-weather').value = acc.weather_condition || '';
            document.getElementById('edit-road').value = acc.road_condition || '';
            document.getElementById('edit-location').value = acc.location_desc || '';
            
            // 显示模态框
            document.getElementById('edit-modal').style.display = 'block';
        } else {
            showAlert(result.message, 'danger');
        }
    } catch (error) {
        console.error('加载数据失败:', error);
        showAlert('加载数据失败', 'danger');
    }
}

// 保存事故
async function saveAccident() {
    try {
        const id = document.getElementById('edit-id').value;
        
        const data = {
            accident_time: formatDateTime(document.getElementById('edit-time').value),
            latitude: parseFloat(document.getElementById('edit-lat').value),
            longitude: parseFloat(document.getElementById('edit-lon').value),
            accident_type: document.getElementById('edit-type').value,
            severity: document.getElementById('edit-severity').value,
            casualties: parseInt(document.getElementById('edit-casualties').value),
            weather_condition: document.getElementById('edit-weather').value,
            road_condition: document.getElementById('edit-road').value,
            location_desc: document.getElementById('edit-location').value
        };
        
        const response = await fetch(`${API_BASE_URL}/accidents/${id}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert('保存成功', 'success');
            closeModal();
            loadAccidents();
        } else {
            showAlert(result.message, 'danger');
        }
    } catch (error) {
        console.error('保存失败:', error);
        showAlert('保存失败', 'danger');
    }
}

// 删除事故
async function deleteAccident(id) {
    if (!confirm('确定要删除这条记录吗？')) return;
    
    try {
        const response = await fetch(`${API_BASE_URL}/accidents/${id}`, {
            method: 'DELETE'
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert('删除成功', 'success');
            loadAccidents();
        } else {
            showAlert(result.message, 'danger');
        }
    } catch (error) {
        console.error('删除失败:', error);
        showAlert('删除失败', 'danger');
    }
}

// 批量删除
async function batchDelete() {
    if (selectedIds.size === 0) {
        showAlert('请先选择要删除的记录', 'warning');
        return;
    }
    
    if (!confirm(`确定要删除选中的 ${selectedIds.size} 条记录吗？`)) return;
    
    try {
        const response = await fetch(`${API_BASE_URL}/accidents/batch-delete`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                ids: Array.from(selectedIds)
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert(result.message, 'success');
            selectedIds.clear();
            document.getElementById('select-all').checked = false;
            loadAccidents();
        } else {
            showAlert(result.message, 'danger');
        }
    } catch (error) {
        console.error('删除失败:', error);
        showAlert('删除失败', 'danger');
    }
}

// 清空所有数据
async function clearAllData() {
    if (!confirm('确定要清空所有事故数据吗？此操作不可恢复！')) return;
    if (!confirm('再次确认：真的要清空所有数据吗？')) return;
    
    try {
        const response = await fetch(`${API_BASE_URL}/accidents/clear`, {
            method: 'POST'
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert(result.message, 'success');
            selectedIds.clear();
            document.getElementById('select-all').checked = false;
            currentPage = 1;
            loadAccidents();
        } else {
            showAlert(result.message, 'danger');
        }
    } catch (error) {
        console.error('清空失败:', error);
        showAlert('清空失败', 'danger');
    }
}

// 清空聚类
async function clearClusters() {
    if (!confirm('确定要清空聚类数据吗？')) return;
    
    try {
        const response = await fetch(`${API_BASE_URL}/clusters/clear`, {
            method: 'POST'
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert(result.message, 'success');
        } else {
            showAlert(result.message, 'danger');
        }
    } catch (error) {
        console.error('清空失败:', error);
        showAlert('清空失败', 'danger');
    }
}

// 关闭模态框
function closeModal() {
    document.getElementById('edit-modal').style.display = 'none';
}

// 时间格式化
function formatDateTime(dateTimeLocal) {
    // 将 datetime-local 格式转换为标准格式
    return dateTimeLocal.replace('T', ' ') + ':00';
}

function formatDateTimeLocal(dateTimeStr) {
    // 将标准时间格式转换为 datetime-local 格式
    if (!dateTimeStr) return '';
    return dateTimeStr.substring(0, 16);
}

// 显示提示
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
    }, 3000);
}

function getAlertIcon(type) {
    const icons = {
        'success': 'check-circle',
        'danger': 'exclamation-circle',
        'warning': 'exclamation-triangle',
        'info': 'info-circle'
    };
    return icons[type] || 'info-circle';
}

// 加载动画
function showLoading() {
    // 可以添加加载动画
}

function hideLoading() {
    // 隐藏加载动画
}

