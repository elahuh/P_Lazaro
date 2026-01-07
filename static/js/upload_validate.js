// Client-side validation for file uploads (PDF/EPUB/MOBI)
(function(){
  const MAX_BYTES = 50 * 1024 * 1024; // 50 MB
  const DOC_ALLOWED_EXTS = ['.pdf', '.epub', '.mobi', '.txt'];
  const IMG_ALLOWED_EXTS = ['.png', '.jpg', '.jpeg', '.webp'];

  function getExt(name){
    const i = name.lastIndexOf('.');
    return i === -1 ? '' : name.slice(i).toLowerCase();
  }

  function showFormError(form, message){
    // Remove existing custom alert
    const existing = form.querySelector('.upload-validation-alert');
    if(existing) existing.remove();

    const div = document.createElement('div');
    div.className = 'alert alert-danger upload-validation-alert';
    div.role = 'alert';
    div.textContent = message;
    form.insertBefore(div, form.firstChild);
    // auto-dismiss after 6s
    setTimeout(()=>{ try{div.remove();}catch(e){} }, 6000);
  }

  function validateFileInput(fileInput){
    if(!fileInput || !fileInput.files || fileInput.files.length === 0) return {ok:true};
    const f = fileInput.files[0];
    if(f.size > MAX_BYTES) return {ok:false, msg: `File too large (${Math.round(f.size/1024/1024)} MB). Max ${MAX_BYTES/1024/1024} MB.`};
    const ext = getExt(f.name);
    // Determine allowed extensions based on input name or id
    const name = (fileInput.name || '').toLowerCase();
    const id = (fileInput.id || '').toLowerCase();
    const isImage = name.includes('image') || id.includes('image') || (fileInput.accept && fileInput.accept.includes('image'));
    const allowed = isImage ? IMG_ALLOWED_EXTS : DOC_ALLOWED_EXTS;
    // If browser provides MIME type, use it as a stronger indicator
    const mime = (f.type || '').toLowerCase();
    if(mime){
      if(isImage){
        if(!(mime.includes('png') || mime.includes('jpeg') || mime.includes('jpg') || mime.includes('webp'))){
          return {ok:false, msg: `Unsupported image MIME type (${mime}). Allowed: PNG, JPEG, WEBP.`};
        }
      } else {
        // for docs allow pdf/epub/mobi
        if(!(mime.includes('pdf') || mime.includes('epub') || mime.includes('mobi') || mime.includes('text'))){
          return {ok:false, msg: `Unsupported file MIME type (${mime}).`};
        }
      }
    }
    if(!allowed.includes(ext)) return {ok:false, msg: `Unsupported file type (${ext}). Allowed: ${allowed.join(', ')}`};
    return {ok:true};
  }

  function attachForm(form){
    if(!form) return;
    form.addEventListener('submit', function(e){
      // find file inputs inside form (name="file") or inputs of type file
      const fileInputs = Array.from(form.querySelectorAll('input[type=file]'));
      for(const fi of fileInputs){
        const res = validateFileInput(fi);
        if(!res.ok){
          e.preventDefault();
          e.stopPropagation();
          showFormError(form, res.msg);
          return false;
        }
      }
    });

    // Optional: preview or filename display
  }

  document.addEventListener('DOMContentLoaded', function(){
    // Attach to common form IDs used by the app
    attachForm(document.getElementById('addBookForm'));
    attachForm(document.getElementById('editBookForm'));
    // Attach to any standalone form that has a file input (e.g., book_form)
    const standalone = document.querySelector('form[enctype="multipart/form-data"]');
    if(standalone) attachForm(standalone);
  });
})();
