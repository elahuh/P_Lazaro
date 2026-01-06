// Live image preview for file inputs named "image"
(function(){
  function makePreviewContainer(input){
    let id = input.id || 'image_preview_' + Math.random().toString(36).slice(2,8);
    let container = input.parentElement.querySelector('.image-preview-container');
    if(!container){
      container = document.createElement('div');
      container.className = 'image-preview-container mt-2';
      const img = document.createElement('img');
      img.className = 'img-preview rounded shadow-sm';
      img.alt = 'Cover preview';
      img.style.maxWidth = '160px';
      img.style.maxHeight = '200px';
      img.style.objectFit = 'cover';
      container.appendChild(img);
      input.parentElement.appendChild(container);
    }
    return container;
  }

  function handleFileChange(e){
    const input = e.target;
    const file = input.files && input.files[0];
    const container = makePreviewContainer(input);
    const img = container.querySelector('img');
    if(!file){ img.src=''; container.style.display='none'; return; }
    if(!file.type.startsWith('image/')){ container.style.display='none'; return; }
    const reader = new FileReader();
    reader.onload = function(ev){
      img.src = ev.target.result;
      container.style.display = 'block';
    };
    reader.readAsDataURL(file);
  }

  document.addEventListener('DOMContentLoaded', function(){
    document.querySelectorAll('input[type=file][name=image]').forEach(function(input){
      input.addEventListener('change', handleFileChange);
      // show preview if file already selected (some browsers retain)
      if(input.files && input.files.length>0) handleFileChange({target:input});
    });
  });
})();
