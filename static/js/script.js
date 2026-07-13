/**
 * Expense Tracker - Client-side Interactive Logic
 */

document.addEventListener('DOMContentLoaded', () => {
  // ─── 1. MOBILE SIDEBAR TOGGLE ───
  const sidebarToggle = document.getElementById('sidebarToggle');
  const sidebar = document.querySelector('.sidebar');
  
  if (sidebarToggle && sidebar) {
    sidebarToggle.addEventListener('click', (e) => {
      e.stopPropagation();
      sidebar.classList.toggle('show');
    });

    // Close sidebar when clicking anywhere else
    document.addEventListener('click', (e) => {
      if (sidebar.classList.contains('show') && !sidebar.contains(e.target) && e.target !== sidebarToggle) {
        sidebar.classList.remove('show');
      }
    });
  }

  // ─── 2. FLASH ALERTS AUTO-DISSOLVE ───
  const alerts = document.querySelectorAll('.flash-wrap .alert');
  alerts.forEach((alert) => {
    setTimeout(() => {
      // Use Bootstrap's alert class method to dismiss it cleanly
      const bsAlert = bootstrap.Alert.getInstance(alert) || new bootstrap.Alert(alert);
      if (bsAlert) {
        bsAlert.close();
      }
    }, 5000);
  });

  // ─── 3. DARK MODE TOGGLING ───
  const themeToggle = document.getElementById('themeToggle');
  const themeIcon = document.getElementById('themeIcon');
  const htmlElement = document.documentElement;

  // Retrieve saved theme preference
  const savedTheme = localStorage.getItem('theme') || 'light';
  htmlElement.setAttribute('data-theme', savedTheme);
  updateThemeIcon(savedTheme);

  if (themeToggle) {
    themeToggle.addEventListener('click', () => {
      const currentTheme = htmlElement.getAttribute('data-theme');
      const targetTheme = currentTheme === 'dark' ? 'light' : 'dark';
      
      htmlElement.setAttribute('data-theme', targetTheme);
      localStorage.setItem('theme', targetTheme);
      updateThemeIcon(targetTheme);
    });
  }

  function updateThemeIcon(theme) {
    if (!themeIcon) return;
    if (theme === 'dark') {
      themeIcon.className = 'fa-solid fa-sun';
    } else {
      themeIcon.className = 'fa-solid fa-moon';
    }
  }

  // ─── 4. LIVE TABLE SEARCH FILTERS ───
  const tableSearch = document.getElementById('tableSearch');
  const dataTable = document.querySelector('.table tbody');

  if (tableSearch && dataTable) {
    tableSearch.addEventListener('keyup', () => {
      const value = tableSearch.value.toLowerCase().trim();
      const rows = dataTable.querySelectorAll('tr');

      rows.forEach((row) => {
        const text = row.textContent.toLowerCase();
        if (text.includes(value)) {
          row.style.display = '';
        } else {
          row.style.display = 'none';
        }
      });
    });
  }
});
