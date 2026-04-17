/* BlogPlatform – Main JS */

document.addEventListener('DOMContentLoaded', function () {

  // Auto-dismiss alerts after 5 seconds
  document.querySelectorAll('.alert').forEach(function (alert) {
    setTimeout(function () {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      bsAlert.close();
    }, 5000);
  });

  // Navbar active link highlighting
  const currentPath = window.location.pathname;
  document.querySelectorAll('.navbar-nav .nav-link').forEach(function (link) {
    if (link.getAttribute('href') === currentPath) {
      link.classList.add('active');
    }
  });

  // Reading progress bar
  const progressBar = document.createElement('div');
  progressBar.id = 'reading-progress';
  progressBar.style.cssText = [
    'position:fixed', 'top:0', 'left:0', 'height:3px',
    'background:var(--primary,#0d6efd)', 'z-index:9999',
    'width:0', 'transition:width .1s linear'
  ].join(';');
  document.body.prepend(progressBar);

  if (document.querySelector('.article-content')) {
    window.addEventListener('scroll', function () {
      const scrollTop = window.scrollY;
      const docHeight = document.documentElement.scrollHeight - window.innerHeight;
      const progress = docHeight > 0 ? (scrollTop / docHeight) * 100 : 0;
      progressBar.style.width = Math.min(progress, 100) + '%';
    });
  }

  // Back-to-top button
  const btn = document.createElement('button');
  btn.innerHTML = '<i class="bi bi-arrow-up"></i>';
  btn.id = 'backToTop';
  btn.setAttribute('aria-label', 'Back to top');
  btn.style.cssText = [
    'position:fixed', 'bottom:2rem', 'right:2rem',
    'width:44px', 'height:44px', 'border-radius:50%',
    'background:#0d6efd', 'color:#fff', 'border:none',
    'display:none', 'align-items:center', 'justify-content:center',
    'font-size:1.1rem', 'cursor:pointer', 'z-index:1000',
    'box-shadow:0 4px 15px rgba(13,110,253,.4)',
    'transition:opacity .2s'
  ].join(';');
  document.body.appendChild(btn);

  window.addEventListener('scroll', function () {
    btn.style.display = window.scrollY > 400 ? 'flex' : 'none';
  });

  btn.addEventListener('click', function () {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  });

  // Image preview for file inputs (outside create page which has its own)
  document.querySelectorAll('input[type="file"][accept*="image"]').forEach(function (input) {
    if (!input.closest('#imagePreview')) {
      input.addEventListener('change', function () {
        const existingPreview = input.parentElement.querySelector('.img-preview-auto');
        if (existingPreview) existingPreview.remove();
        if (input.files[0]) {
          const reader = new FileReader();
          reader.onload = function (e) {
            const img = document.createElement('img');
            img.src = e.target.result;
            img.className = 'img-fluid rounded-3 mt-2 img-preview-auto';
            img.style.maxHeight = '150px';
            input.parentElement.appendChild(img);
          };
          reader.readAsDataURL(input.files[0]);
        }
      });
    }
  });

  // Confirm delete modals
  document.querySelectorAll('[data-confirm]').forEach(function (el) {
    el.addEventListener('click', function (e) {
      if (!confirm(this.dataset.confirm)) e.preventDefault();
    });
  });

});
