document.addEventListener('DOMContentLoaded', function() {
  // Sidebar toggle on mobile
  const sidebarToggle = document.getElementById('sidebarToggle');
  const sidebar = document.getElementById('sidebar');
  if (sidebarToggle && sidebar) {
    sidebarToggle.addEventListener('click', () => sidebar.classList.toggle('show'));
  }

  // Auto-dismiss alerts
  setTimeout(() => {
    document.querySelectorAll('.alert-auto-dismiss').forEach(el => {
      el.style.transition = 'opacity 0.5s';
      el.style.opacity = '0';
      setTimeout(() => el.remove(), 500);
    });
  }, 4000);

  // Active sidebar links
  const currentPath = window.location.pathname;
  document.querySelectorAll('.sidebar-nav .nav-link').forEach(link => {
    if (link.getAttribute('href') && currentPath.startsWith(link.getAttribute('href')) && link.getAttribute('href') !== '/') {
      link.classList.add('active');
    }
  });

  // Estimate item calculations
  function calcEstimateRow(row) {
    const mat = parseFloat(row.querySelector('[name*="material_cost"]')?.value || 0);
    const lab = parseFloat(row.querySelector('[name*="labor_cost"]')?.value || 0);
    const inst = parseFloat(row.querySelector('[name*="installation_cost"]')?.value || 0);
    const qty = parseInt(row.querySelector('[name*="quantity"]')?.value || 1);
    const total = (mat + lab + inst) * qty;
    const totalEl = row.querySelector('.line-total');
    if (totalEl) totalEl.textContent = '$' + total.toFixed(2);
    return total;
  }

  function updateEstimateTotals() {
    let subtotal = 0;
    document.querySelectorAll('.estimate-item-row').forEach(row => {
      if (!row.querySelector('[name*="DELETE"]')?.checked) {
        subtotal += calcEstimateRow(row);
      }
    });
    const taxRate = parseFloat(document.getElementById('id_tax_rate')?.value || 0);
    const permitCost = parseFloat(document.getElementById('id_permit_cost')?.value || 0);
    const priorityCharge = parseFloat(document.getElementById('id_priority_charge')?.value || 0);
    const sub = subtotal + permitCost + priorityCharge;
    const tax = sub * taxRate / 100;
    const total = sub + tax;
    document.getElementById('summary-subtotal') && (document.getElementById('summary-subtotal').textContent = '$' + sub.toFixed(2));
    document.getElementById('summary-tax') && (document.getElementById('summary-tax').textContent = '$' + tax.toFixed(2));
    document.getElementById('summary-total') && (document.getElementById('summary-total').textContent = '$' + total.toFixed(2));
  }

  document.querySelectorAll('.estimate-item-row input').forEach(inp => {
    inp.addEventListener('input', updateEstimateTotals);
  });
  document.getElementById('id_tax_rate')?.addEventListener('input', updateEstimateTotals);
  document.getElementById('id_permit_cost')?.addEventListener('input', updateEstimateTotals);
  document.getElementById('id_priority_charge')?.addEventListener('input', updateEstimateTotals);
  updateEstimateTotals();

  // Auto-populate sign pricing via AJAX
  document.querySelectorAll('[name*="sign_type"]').forEach(sel => {
    sel.addEventListener('change', function() {
      const row = this.closest('.estimate-item-row');
      if (!row) return;
      const width = row.querySelector('[name*="width"]')?.value || 0;
      const height = row.querySelector('[name*="height"]')?.value || 0;
      if (!this.value) return;
      fetch(`/pricing/api/get-pricing/?sign_type_id=${this.value}&width=${width}&height=${height}`)
        .then(r => r.json())
        .then(data => {
          if (!data.error) {
            row.querySelector('[name*="material_cost"]') && (row.querySelector('[name*="material_cost"]').value = data.material_cost);
            row.querySelector('[name*="labor_cost"]') && (row.querySelector('[name*="labor_cost"]').value = data.labor_cost);
            row.querySelector('[name*="installation_cost"]') && (row.querySelector('[name*="installation_cost"]').value = data.installation_cost);
            if (document.getElementById('id_tax_rate') && !document.getElementById('id_tax_rate').value) {
              document.getElementById('id_tax_rate').value = data.tax_rate;
            }
            updateEstimateTotals();
          }
        }).catch(() => {});
    });
  });

  // Confirm delete
  document.querySelectorAll('.confirm-delete').forEach(btn => {
    btn.addEventListener('click', e => {
      if (!confirm('Are you sure you want to delete this? This action cannot be undone.')) {
        e.preventDefault();
      }
    });
  });

  // Progress bar animation
  document.querySelectorAll('.progress-fill').forEach(el => {
    const width = el.getAttribute('data-width') || '0';
    el.style.width = width + '%';
  });
});
