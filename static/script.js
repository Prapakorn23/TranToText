document.addEventListener('DOMContentLoaded', function () {
  var resetBtn = document.getElementById('resetBtn');
  var fileInput = document.getElementById('file');
  var fileLabel = document.querySelector('.file-label span');
  var fileUploadArea = document.querySelector('.file-upload-area');
  
  // Debounce utility function
  function debounce(func, wait) {
    var timeout;
    return function executedFunction() {
      var later = function() {
        clearTimeout(timeout);
        func.apply(this, arguments);
      };
      clearTimeout(timeout);
      timeout = setTimeout(later, wait);
    };
  }
  
  // Throttle utility function
  function throttle(func, limit) {
    var inThrottle;
    return function() {
      var args = arguments;
      var context = this;
      if (!inThrottle) {
        func.apply(context, args);
        inThrottle = true;
        setTimeout(() => inThrottle = false, limit);
      }
    };
  }

  // Prevent browser confirmation dialog when leaving page
  var preventConfirmation = function(e) {
    // Don't show confirmation dialog - return empty string
    return '';
  };
  
  window.addEventListener('beforeunload', preventConfirmation);

  // Prevent confirmation dialog on form submission
  var uploadForm = document.getElementById('uploadForm');
  if (uploadForm) {
    uploadForm.addEventListener('submit', function(e) {
      // Clear any form state that might trigger confirmation
      window.removeEventListener('beforeunload', preventConfirmation);
    });
  }

  // Handle file selection
  if (fileInput) {
    fileInput.addEventListener('change', function(e) {
      var file = e.target.files[0];
      if (file) {
        var uploadTitle = document.querySelector('.upload-title');
        var uploadSubtitle = document.querySelector('.upload-subtitle');
        
        if (uploadTitle) uploadTitle.textContent = '📄 ' + file.name;
        if (uploadSubtitle) uploadSubtitle.textContent = formatFileSize(file.size);
        fileLabel.style.color = 'var(--primary)';
        fileUploadArea.classList.add('file-selected');
        
        // Add file type indicator
        var fileType = getFileType(file.name);
        if (uploadSubtitle) {
          uploadSubtitle.textContent = fileType + ' • ' + formatFileSize(file.size);
        }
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
        var uploadTitle = document.querySelector('.upload-title');
        var uploadSubtitle = document.querySelector('.upload-subtitle');
        
        if (uploadTitle) uploadTitle.textContent = '📄 ' + file.name;
        var fileType = getFileType(file.name);
        if (uploadSubtitle) {
          uploadSubtitle.textContent = fileType + ' • ' + formatFileSize(file.size);
        }
        fileLabel.style.color = 'var(--primary)';
        fileUploadArea.classList.add('file-selected');
        
        // Trigger change event
        var event = new Event('change', { bubbles: true });
        fileInput.dispatchEvent(event);
      }
    }
  }

  // Handle form submission with loading state
  if (uploadForm) {
    uploadForm.addEventListener('submit', function(e) {
      var submitBtn = uploadForm.querySelector('button[type="submit"]');
      var downloadBtn = uploadForm.querySelector('button[name="download"]');
      var progressBar = document.getElementById('uploadProgress');
      var progressFill = document.getElementById('progressFill');
      
      // Show progress bar
      if (progressBar && progressFill) {
        progressBar.style.display = 'block';
        progressFill.style.width = '0%';
        
        // Simulate progress
        var progress = 0;
        var progressInterval = setInterval(function() {
          progress += Math.random() * 15;
          if (progress > 90) progress = 90;
          progressFill.style.width = progress + '%';
        }, 200);
        
        // Store interval for cleanup
        uploadForm.progressInterval = progressInterval;
      }
      
      // Show loading state for the clicked button
      if (e.submitter === submitBtn) {
        submitBtn.classList.add('loading');
        submitBtn.innerHTML = '<span class="btn-icon">⏳</span>กำลังแปลง...';
        submitBtn.disabled = true;
      } else if (e.submitter === downloadBtn) {
        downloadBtn.classList.add('loading');
        downloadBtn.innerHTML = '<span class="btn-icon">⏳</span>กำลังดาวน์โหลด...';
        downloadBtn.disabled = true;
      }
      
      // Clear any form state that might trigger confirmation dialog
      window.removeEventListener('beforeunload', preventConfirmation);
    });
  }

  // Handle reset button
  if (resetBtn) {
    resetBtn.addEventListener('click', function () {
      var form = document.getElementById('uploadForm');
      var errorBox = document.getElementById('errorBox');
      var resultSection = document.getElementById('resultSection');
      var resultText = document.getElementById('resultText');
      var summarySection = document.getElementById('summarySection');
      var summaryText = document.getElementById('summaryText');
      var summarySkeleton = document.getElementById('summarySkeleton');
      var processingStats = document.getElementById('processingStats');
      var progressBar = document.getElementById('uploadProgress');

      // Use requestAnimationFrame for smooth reset
      requestAnimationFrame(() => {
        if (form) {
          form.reset();
          // Clear progress interval if exists
          if (form.progressInterval) {
            clearInterval(form.progressInterval);
            form.progressInterval = null;
          }
        }
        if (fileInput) fileInput.value = '';
        var uploadTitle = document.querySelector('.upload-title');
        var uploadSubtitle = document.querySelector('.upload-subtitle');
        if (uploadTitle) uploadTitle.textContent = 'เลือกไฟล์หรือลากมาวางที่นี่';
        if (uploadSubtitle) uploadSubtitle.textContent = 'รองรับ PDF, DOCX, TXT, JPG, PNG, GIF';
        fileLabel.style.color = '';
        if (fileUploadArea) {
          fileUploadArea.classList.remove('file-selected', 'dragover');
        }
        if (errorBox) errorBox.style.display = 'none';
        if (resultSection) resultSection.style.display = 'none';
        if (resultText) resultText.value = '';
        if (summarySection) summarySection.style.display = 'none';
        if (summaryText) summaryText.value = '';
        if (summarySkeleton) summarySkeleton.style.display = 'none';
        if (processingStats) {
          processingStats.style.display = 'none';
          processingStats.style.opacity = '0';
          processingStats.style.transform = 'translateY(-10px)';
        }
        if (progressBar) progressBar.style.display = 'none';
        
        // Clear any form state that might trigger confirmation dialog
        window.removeEventListener('beforeunload', preventConfirmation);
      });
    });
  }
});

// Utility functions
function formatFileSize(bytes) {
  if (bytes === 0) return '0 Bytes';
  var k = 1024;
  var sizes = ['Bytes', 'KB', 'MB', 'GB'];
  var i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function getFileType(filename) {
  var ext = filename.split('.').pop().toLowerCase();
  var types = {
    'pdf': '📄 PDF Document',
    'docx': '📝 Word Document',
    'doc': '📝 Word Document',
    'txt': '📄 Text File',
    'jpg': '🖼️ JPEG Image',
    'jpeg': '🖼️ JPEG Image',
    'png': '🖼️ PNG Image',
    'gif': '🖼️ GIF Image',
    'bmp': '🖼️ BMP Image',
    'tiff': '🖼️ TIFF Image'
  };
  return types[ext] || '📄 File';
}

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

  // Prevent multiple simultaneous requests
  if (summarizeBtn.disabled) {
    return;
  }

  // Show loading state with smooth animation and appropriate message
  summarizeBtn.classList.add('loading');
  var loadingMessage = textLength > 50000 ? 'กำลังสรุปข้อความยาว...' :
                       textLength > 20000 ? 'กำลังสรุปข้อความใหญ่...' :
                       textLength > 10000 ? 'กำลังสรุปข้อความ...' :
                       'กำลังสรุป...';
  summarizeBtn.innerHTML = '<span class="btn-icon">⏳</span>' + loadingMessage;
  summarizeBtn.disabled = true;
  
  // Use requestAnimationFrame for smooth UI updates
  requestAnimationFrame(() => {
    // Show summary section with skeleton loading
    summarySection.style.display = 'block';
    summarySkeleton.style.display = 'block';
    summaryText.style.display = 'none';
    
    // Hide stats initially
    if (processingStats) {
      processingStats.style.display = 'none';
    }

    // Smooth scroll to summary section with throttling
    var smoothScroll = throttle(() => {
      summarySection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 100);
    
    requestAnimationFrame(() => {
      smoothScroll();
    });
  });

  // Start timing
  var startTime = Date.now();

  // Use AbortController for request cancellation with extended timeout for large texts
  var controller = new AbortController();
  var textLength = resultText.value.length;
  var timeoutDuration = textLength > 50000 ? 120000 : // 2 minutes for very large texts
                        textLength > 20000 ? 90000 :  // 1.5 minutes for large texts
                        textLength > 10000 ? 60000 :  // 1 minute for medium-large texts
                        30000; // 30 seconds for smaller texts
  var timeoutId = setTimeout(() => controller.abort(), timeoutDuration);

  fetch('/summarize', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      text: resultText.value,
      lang: 'auto'  // Auto-detect language
    }),
    signal: controller.signal
  })
  .then(response => {
    clearTimeout(timeoutId);
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`);
    }
    return response.json();
  })
  .then(data => {
    if (data.error) {
      throw new Error(data.error);
    }
    
    // Use requestAnimationFrame for smooth content updates
    requestAnimationFrame(() => {
      // Use API timing data if available, otherwise calculate client-side
      var processingTime = data.processing_time || ((Date.now() - startTime) / 1000).toFixed(2) + ' วินาที';
      
      // Hide skeleton and show content with animation
      summarySkeleton.style.display = 'none';
      summaryText.style.display = 'block';
      
      // Smooth content update
      requestAnimationFrame(() => {
        summaryText.value = data.summary;
        
        // Show processing stats with animation
        if (processingStats) {
          document.getElementById('processingTime').textContent = processingTime;
          document.getElementById('textLength').textContent = data.text_length ? data.text_length.toLocaleString() + ' ตัวอักษร' : '-';
          document.getElementById('summaryLength').textContent = data.summary_length ? data.summary_length.toLocaleString() + ' ตัวอักษร' : '-';
          processingStats.style.display = 'flex';
          
          // Animate stats appearance
          requestAnimationFrame(() => {
            processingStats.style.opacity = '1';
            processingStats.style.transform = 'translateY(0)';
          });
        }
      });
    });
  })
  .catch(error => {
    clearTimeout(timeoutId);
    var errorMessage = 'เกิดข้อผิดพลาดในการเชื่อมต่อ';
    
    if (error.name === 'AbortError') {
      errorMessage = textLength > 50000 ? 
        'การประมวลผลข้อความยาวใช้เวลานานเกินไป กรุณาลองใหม่อีกครั้ง' :
        'การประมวลผลใช้เวลานานเกินไป กรุณาลองใหม่อีกครั้ง';
    } else if (error.name === 'TypeError' && error.message.includes('fetch')) {
      errorMessage = 'ไม่สามารถเชื่อมต่อกับเซิร์ฟเวอร์ได้ กรุณาตรวจสอบการเชื่อมต่ออินเทอร์เน็ต';
    } else if (error.message) {
      errorMessage = error.message;
    }
    
    // Show error with smooth animation
    requestAnimationFrame(() => {
      summarySkeleton.style.display = 'none';
      summaryText.style.display = 'block';
      summaryText.value = '';
      
      // Show error in summary text area with smooth animation
      summaryText.classList.add('textarea-error');
      summaryText.placeholder = errorMessage;
      
      // Reset error state after 5 seconds
      setTimeout(() => {
        requestAnimationFrame(() => {
          summaryText.classList.remove('textarea-error');
          summaryText.placeholder = '';
        });
      }, 5000);
    });
    
    console.error('Summarization error:', error);
  })
  .finally(() => {
    // Reset button state with smooth animation
    requestAnimationFrame(() => {
      summarizeBtn.classList.remove('loading');
      summarizeBtn.innerHTML = '<span class="btn-icon">🤖</span>สรุปด้วย AI';
      summarizeBtn.disabled = false;
    });
  });
}

function downloadSummary() {
  var summaryText = document.getElementById('summaryText');
  var filename = document.querySelector('.file-info h2').textContent.replace('📄 ', '');
  var downloadBtn = event.target.closest('button');

  if (!summaryText || !summaryText.value.trim()) {
    alert('ไม่มีข้อความสรุปที่จะดาวน์โหลด');
    return;
  }

  // Show loading state
  if (downloadBtn) {
    var originalText = downloadBtn.innerHTML;
    downloadBtn.innerHTML = '<span class="btn-icon">⏳</span>กำลังดาวน์โหลด...';
    downloadBtn.disabled = true;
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
    // Use requestAnimationFrame for smooth download
    requestAnimationFrame(() => {
      var url = window.URL.createObjectURL(blob);
      var a = document.createElement('a');
      a.href = url;
      a.download = filename.replace(/\.(pdf|docx|txt)$/, '_summary.txt');
      a.style.display = 'none';
      document.body.appendChild(a);
      a.click();
      
      // Clean up
      requestAnimationFrame(() => {
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
      });
    });
  })
  .catch(error => {
    console.error('Download error:', error);
    var errorMessage = 'เกิดข้อผิดพลาดในการดาวน์โหลด';
    
    if (error.name === 'TypeError' && error.message.includes('fetch')) {
      errorMessage = 'ไม่สามารถเชื่อมต่อกับเซิร์ฟเวอร์ได้ กรุณาตรวจสอบการเชื่อมต่ออินเทอร์เน็ต';
    } else if (error.message) {
      errorMessage = error.message;
    }
    
    alert(errorMessage);
  })
  .finally(() => {
    // Reset button state
    if (downloadBtn) {
      downloadBtn.innerHTML = '<span class="btn-icon">💾</span>ดาวน์โหลด';
      downloadBtn.disabled = false;
    }
  });
}

function copyToClipboard(textareaId) {
  var textarea = document.getElementById(textareaId);
  var button = event.target.closest('button');
  
  if (!textarea || !textarea.value.trim()) {
    alert('ไม่มีข้อความที่จะคัดลอก');
    return;
  }

  // Show loading state
  if (button) {
    var originalText = button.innerHTML;
    button.innerHTML = '<span class="btn-icon">⏳</span>กำลังคัดลอก...';
    button.disabled = true;
  }

  // Use modern clipboard API with fallback
  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(textarea.value).then(() => {
      showCopySuccess(button, originalText);
    }).catch(() => {
      // Fallback to execCommand
      fallbackCopy(textarea, button, originalText);
    });
  } else {
    // Fallback for older browsers
    fallbackCopy(textarea, button, originalText);
  }
}

function fallbackCopy(textarea, button, originalText) {
  try {
    textarea.select();
    textarea.setSelectionRange(0, 99999); // For mobile devices
    document.execCommand('copy');
    showCopySuccess(button, originalText);
  } catch (err) {
    console.error('Copy failed:', err);
    var errorMessage = 'ไม่สามารถคัดลอกได้';
    
    if (err.name === 'NotAllowedError') {
      errorMessage = 'กรุณาอนุญาตการเข้าถึงคลิปบอร์ดในเบราว์เซอร์';
    } else if (err.name === 'NotSupportedError') {
      errorMessage = 'เบราว์เซอร์ไม่รองรับการคัดลอก กรุณาคัดลอกด้วยตนเอง';
    } else if (err.message) {
      errorMessage = err.message;
    }
    
    showCopyError(button, originalText, errorMessage);
  }
}

function showCopySuccess(button, originalText) {
  if (button) {
    requestAnimationFrame(() => {
      button.innerHTML = '<span class="btn-icon">✅</span>คัดลอกแล้ว';
      button.classList.add('btn-success');
      button.disabled = false;
      
      setTimeout(() => {
        requestAnimationFrame(() => {
          button.innerHTML = originalText;
          button.classList.remove('btn-success');
        });
      }, 2000);
    });
  }
}

function showCopyError(button, originalText, errorMessage) {
  if (button) {
    requestAnimationFrame(() => {
      button.innerHTML = '<span class="btn-icon">❌</span>คัดลอกไม่ได้';
      button.classList.add('btn-error');
      button.disabled = false;
      
      // Show error message if provided
      if (errorMessage && errorMessage !== 'ไม่สามารถคัดลอกได้') {
        setTimeout(() => {
          alert(errorMessage);
        }, 100);
      }
      
      setTimeout(() => {
        requestAnimationFrame(() => {
          button.innerHTML = originalText;
          button.classList.remove('btn-error');
        });
      }, 2000);
    });
  }
}

function clearSummary() {
  var summaryText = document.getElementById('summaryText');
  var processingStats = document.getElementById('processingStats');
  var summarySection = document.getElementById('summarySection');
  var summarySkeleton = document.getElementById('summarySkeleton');
  var clearBtn = event.target.closest('button');

  if (!summaryText) {
    alert('ไม่พบส่วนสรุปข้อความ');
    return;
  }

  // Check if there's content to clear
  if (!summaryText.value.trim()) {
    alert('ไม่มีเนื้อหาสรุปที่จะล้าง');
    return;
  }

  // Show loading state
  if (clearBtn) {
    var originalText = clearBtn.innerHTML;
    clearBtn.innerHTML = '<span class="btn-icon">⏳</span>กำลังล้าง...';
    clearBtn.disabled = true;
  }

  // Clear content with smooth animation
  requestAnimationFrame(() => {
    // Clear summary text
    summaryText.value = '';
    
    // Hide processing stats with animation
    if (processingStats) {
      processingStats.style.opacity = '0';
      processingStats.style.transform = 'translateY(-10px)';
      
      setTimeout(() => {
        requestAnimationFrame(() => {
          processingStats.style.display = 'none';
        });
      }, 300);
    }
    
    // Hide skeleton loading if visible
    if (summarySkeleton) {
      summarySkeleton.style.display = 'none';
    }
    
    // Show success message briefly
    if (clearBtn) {
      requestAnimationFrame(() => {
        clearBtn.innerHTML = '<span class="btn-icon">✅</span>ล้างแล้ว';
        clearBtn.classList.add('btn-success');
        
        setTimeout(() => {
          requestAnimationFrame(() => {
            clearBtn.innerHTML = originalText;
            clearBtn.classList.remove('btn-success');
            clearBtn.disabled = false;
          });
        }, 1500);
      });
    }
  });
}