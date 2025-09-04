document.addEventListener('DOMContentLoaded', function () {
  var resetBtn = document.getElementById('resetBtn');
  if (!resetBtn) return;

  resetBtn.addEventListener('click', function () {
    var form = document.getElementById('uploadForm');
    var fileInput = document.getElementById('file');
    var errorBox = document.getElementById('errorBox');
    var resultSection = document.getElementById('resultSection');
    var resultText = document.getElementById('resultText');
    var summarySection = document.getElementById('summarySection');

    if (form) form.reset();
    if (fileInput) fileInput.value = '';
    if (errorBox) errorBox.style.display = 'none';
    if (resultSection) resultSection.style.display = 'none';
    if (resultText) resultText.value = '';
    if (summarySection) summarySection.style.display = 'none';
  });
});

function summarizeText() {
  var resultText = document.getElementById('resultText');
  var summarySection = document.getElementById('summarySection');
  var summaryText = document.getElementById('summaryText');
  var summarizeBtn = document.getElementById('summarizeBtn');
  var thaiToggle = document.getElementById('thaiToggle');
  var summaryTypeSelect = document.getElementById('summaryTypeSelect');
  var modelTypeSelect = document.getElementById('modelTypeSelect');

  if (!resultText || !resultText.value.trim()) {
    alert('ไม่มีข้อความที่จะสรุป');
    return;
  }

  // Show loading state
  summarizeBtn.textContent = 'กำลังสรุป...';
  summarizeBtn.disabled = true;
  
  // Show progress indicator
  document.getElementById('progressIndicator').style.display = 'flex';

  // Reset stats
  document.getElementById('elapsedTime').textContent = '-';
  document.getElementById('textLength').textContent = '-';
  document.getElementById('summaryLength').textContent = '-';
  document.getElementById('processingSpeed').textContent = '-';
  document.getElementById('timeSaved').textContent = '-';
  document.getElementById('compressionRatio').textContent = '-';
  document.getElementById('efficiencyScore').textContent = '-';

  fetch('/summarize', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      text: resultText.value,
      lang: (thaiToggle && thaiToggle.checked) ? 'th' : 'auto',
      provider: 'auto',
      summary_type: summaryTypeSelect.value,
      model_type: modelTypeSelect.value
    })
  })
  .then(response => response.json())
  .then(data => {
    if (data.error) {
      alert('เกิดข้อผิดพลาด: ' + data.error);
    } else {
      summaryText.value = data.summary;
      summarySection.style.display = 'block';
      
      // Update statistics
      document.getElementById('elapsedTime').textContent = data.elapsed_time + ' วินาที';
      document.getElementById('textLength').textContent = data.text_length + ' ตัวอักษร';
      document.getElementById('summaryLength').textContent = data.summary.length + ' ตัวอักษร';
      
      // Calculate processing speed
      var speed = Math.round(data.text_length / data.elapsed_time);
      document.getElementById('processingSpeed').textContent = speed + ' ตัวอักษร/วินาที';
      
      // Calculate time saved (assuming average reading speed of 200 words per minute)
      var estimatedReadingTime = Math.round((data.text_length / 5) / 200 * 60); // 5 chars per word, 200 wpm
      var timeSaved = Math.max(0, estimatedReadingTime - data.elapsed_time);
      document.getElementById('timeSaved').textContent = timeSaved + ' วินาที';
      
      // Calculate compression ratio
      var compressionRatio = Math.round((1 - data.summary.length / data.text_length) * 100);
      document.getElementById('compressionRatio').textContent = compressionRatio + '%';
      
      // Calculate efficiency score (combination of speed and compression)
      var efficiencyScore = Math.round((speed * compressionRatio) / 100);
      document.getElementById('efficiencyScore').textContent = efficiencyScore + ' คะแนน';
      
      // Save to history with enhanced data
      var filename = document.querySelector('.result-header h2').textContent.replace('ผลลัพธ์: ', '');
      var historyItem = {
        filename: filename,
        elapsed_time: data.elapsed_time,
        text_length: data.text_length,
        summary_length: data.summary.length,
        speed: speed,
        timestamp: new Date().toLocaleString('th-TH'),
        summary_type: data.summary_type,
        model_type: data.model_type,
        compression_ratio: compressionRatio,
        time_saved: timeSaved
      };
      
      var history = JSON.parse(localStorage.getItem('summaryHistory') || '[]');
      history.unshift(historyItem);
      if (history.length > 10) history.pop(); // Keep only last 10 items
      localStorage.setItem('summaryHistory', JSON.stringify(history));
    }
  })
  .catch(error => {
    alert('เกิดข้อผิดพลาดในการเชื่อมต่อ: ' + error);
  })
  .finally(() => {
    summarizeBtn.textContent = 'สรุปข้อความ';
    summarizeBtn.disabled = false;
    
    // Hide progress indicator
    document.getElementById('progressIndicator').style.display = 'none';
  });
}

function showSummaryHistory() {
  var history = JSON.parse(localStorage.getItem('summaryHistory') || '[]');
  
  if (history.length === 0) {
    alert('ยังไม่มีประวัติการสรุป');
    return;
  }
  
  var historyText = 'ประวัติการสรุปล่าสุด:\n\n';
  history.forEach(function(item, index) {
    historyText += `${index + 1}. ${item.filename}\n`;
    historyText += `   เวลา: ${item.elapsed_time} วินาที\n`;
    historyText += `   ความยาว: ${item.text_length} ตัวอักษร\n`;
    historyText += `   ความเร็ว: ${item.speed} ตัวอักษร/วินาที\n`;
    historyText += `   อัตราการบีบอัด: ${item.compression_ratio || 'N/A'}%\n`;
    historyText += `   ประหยัดเวลา: ${item.time_saved || 'N/A'} วินาที\n`;
    if (item.summary_type) {
      historyText += `   ประเภทสรุป: ${item.summary_type}\n`;
    }
    if (item.model_type) {
      historyText += `   ประเภทโมเดล: ${item.model_type}\n`;
    }
    historyText += `   วันที่: ${item.timestamp}\n\n`;
  });
  
  alert(historyText);
}

function downloadSummary() {
  var summaryText = document.getElementById('summaryText');
  var filename = document.querySelector('.result-header h2').textContent.replace('ผลลัพธ์: ', '');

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


