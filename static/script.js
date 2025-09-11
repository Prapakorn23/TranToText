document.addEventListener('DOMContentLoaded', function () {
  var resetBtn = document.getElementById('resetBtn');
  var fileInput = document.getElementById('file');
  var fileLabel = document.querySelector('.file-label span');
  var fileUploadArea = document.querySelector('.file-upload-area');

  // Handle file selection
  if (fileInput) {
    fileInput.addEventListener('change', function(e) {
      var file = e.target.files[0];
      if (file) {
        fileLabel.textContent = '📄 ' + file.name;
        fileLabel.style.color = 'var(--primary)';
        fileUploadArea.classList.add('file-selected');
      }
    });
  }

  // Drag and drop functionality
  if (fileUploadArea) {
    // Prevent default drag behaviors
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
      fileUploadArea.addEventListener(eventName, preventDefaults, false);
      document.body.addEventListener(eventName, preventDefaults, false);
    });

    // Highlight drop area when item is dragged over it
    ['dragenter', 'dragover'].forEach(eventName => {
      fileUploadArea.addEventListener(eventName, highlight, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
      fileUploadArea.addEventListener(eventName, unhighlight, false);
    });

    // Handle dropped files
    fileUploadArea.addEventListener('drop', handleDrop, false);

    function preventDefaults(e) {
      e.preventDefault();
      e.stopPropagation();
    }

    function highlight(e) {
      fileUploadArea.classList.add('dragover');
    }

    function unhighlight(e) {
      fileUploadArea.classList.remove('dragover');
    }

    function handleDrop(e) {
      var dt = e.dataTransfer;
      var files = dt.files;
      
      if (files.length > 0) {
        fileInput.files = files;
        var file = files[0];
        fileLabel.textContent = '📄 ' + file.name;
        fileLabel.style.color = 'var(--primary)';
        fileUploadArea.classList.add('file-selected');
        
        // Trigger change event
        var event = new Event('change', { bubbles: true });
        fileInput.dispatchEvent(event);
      }
    }
  }

  // Handle reset button
  if (resetBtn) {
    resetBtn.addEventListener('click', function () {
      var form = document.getElementById('uploadForm');
      var errorBox = document.getElementById('errorBox');
      var resultSection = document.getElementById('resultSection');
      var resultText = document.getElementById('resultText');
      var summarySection = document.getElementById('summarySection');

      if (form) form.reset();
      if (fileInput) fileInput.value = '';
      if (fileLabel) {
        fileLabel.textContent = 'เลือกไฟล์ (.pdf, .docx, .txt, .jpg, .png)';
        fileLabel.style.color = '';
      }
      if (fileUploadArea) {
        fileUploadArea.classList.remove('file-selected', 'dragover');
      }
      if (errorBox) errorBox.style.display = 'none';
      if (resultSection) resultSection.style.display = 'none';
      if (resultText) resultText.value = '';
      if (summarySection) summarySection.style.display = 'none';
    });
  }
});

function summarizeText() {
  var resultText = document.getElementById('resultText');
  var summarySection = document.getElementById('summarySection');
  var summaryText = document.getElementById('summaryText');
  var summarizeBtn = document.getElementById('summarizeBtn');
  var processingStats = document.getElementById('processingStats');
  var summarySkeleton = document.getElementById('summarySkeleton');

  if (!resultText || !resultText.value.trim()) {
    alert('ไม่มีข้อความที่จะสรุป');
    return;
  }

  // Show loading state with smooth animation
  summarizeBtn.classList.add('loading');
  summarizeBtn.innerHTML = '<span class="btn-icon">⏳</span>กำลังสรุป...';
  summarizeBtn.disabled = true;
  
  // Show summary section with skeleton loading
  summarySection.style.display = 'block';
  summarySkeleton.style.display = 'block';
  summaryText.style.display = 'none';
  
  // Hide stats initially
  if (processingStats) {
    processingStats.style.display = 'none';
  }

  // Smooth scroll to summary section
  setTimeout(() => {
    summarySection.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }, 100);

  // Start timing
  var startTime = Date.now();

  fetch('/summarize', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      text: resultText.value,
      lang: 'auto'  // Auto-detect language
    })
  })
  .then(response => response.json())
  .then(data => {
    if (data.error) {
      alert('เกิดข้อผิดพลาด: ' + data.error);
      // Hide skeleton on error
      summarySkeleton.style.display = 'none';
      summaryText.style.display = 'block';
    } else {
      // Use API timing data if available, otherwise calculate client-side
      var processingTime = data.processing_time || ((Date.now() - startTime) / 1000).toFixed(2) + ' วินาที';
      
      // Hide skeleton and show content with animation
      summarySkeleton.style.display = 'none';
      summaryText.style.display = 'block';
      summaryText.value = data.summary;
      
      // Show processing stats with animation
      if (processingStats) {
        document.getElementById('processingTime').textContent = processingTime;
        processingStats.style.display = 'flex';
        
        // Animate stats appearance
        setTimeout(() => {
          processingStats.style.opacity = '1';
          processingStats.style.transform = 'translateY(0)';
        }, 200);
      }
    }
  })
  .catch(error => {
    alert('เกิดข้อผิดพลาดในการเชื่อมต่อ: ' + error);
    // Hide skeleton on error
    summarySkeleton.style.display = 'none';
    summaryText.style.display = 'block';
  })
  .finally(() => {
    // Reset button state
    summarizeBtn.classList.remove('loading');
    summarizeBtn.innerHTML = '<span class="btn-icon">🤖</span>สรุปด้วย AI';
    summarizeBtn.disabled = false;
  });
}

function downloadSummary() {
  var summaryText = document.getElementById('summaryText');
  var filename = document.querySelector('.file-info h2').textContent.replace('📄 ', '');

  if (!summaryText || !summaryText.value.trim()) {
    alert('ไม่มีข้อความสรุปที่จะดาวน์โหลด');
    return;
  }

  fetch('/download_summary', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      summary: summaryText.value,
      filename: filename
    })
  })
  .then(response => {
    if (response.ok) {
      return response.blob();
    }
    throw new Error('เกิดข้อผิดพลาดในการดาวน์โหลด');
  })
  .then(blob => {
    var url = window.URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url;
    a.download = filename.replace('.pdf', '_summary.txt');
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    document.body.removeChild(a);
  })
  .catch(error => {
    alert('เกิดข้อผิดพลาด: ' + error);
  });
}

function copyToClipboard(textareaId) {
  var textarea = document.getElementById(textareaId);
  if (!textarea || !textarea.value.trim()) {
    alert('ไม่มีข้อความที่จะคัดลอก');
    return;
  }

  textarea.select();
  textarea.setSelectionRange(0, 99999); // For mobile devices

  try {
    document.execCommand('copy');
    // Show temporary success message
    var button = event.target.closest('button');
    var originalText = button.innerHTML;
    button.innerHTML = '<span class="btn-icon">✅</span>คัดลอกแล้ว';
    button.style.background = 'rgba(34, 197, 94, 0.2)';
    button.style.color = '#22c55e';
    
    setTimeout(() => {
      button.innerHTML = originalText;
      button.style.background = '';
      button.style.color = '';
    }, 2000);
  } catch (err) {
    // Fallback for modern browsers
    navigator.clipboard.writeText(textarea.value).then(() => {
      var button = event.target.closest('button');
      var originalText = button.innerHTML;
      button.innerHTML = '<span class="btn-icon">✅</span>คัดลอกแล้ว';
      button.style.background = 'rgba(34, 197, 94, 0.2)';
      button.style.color = '#22c55e';
      
      setTimeout(() => {
        button.innerHTML = originalText;
        button.style.background = '';
        button.style.color = '';
      }, 2000);
    }).catch(() => {
      alert('ไม่สามารถคัดลอกข้อความได้');
    });
  }
}


