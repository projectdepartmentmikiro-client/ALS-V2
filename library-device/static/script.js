const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const preview = document.getElementById('preview');
const captureBtn = document.getElementById('captureBtn');
const photoInput = document.getElementById('photo_base64');
const returnForm = document.getElementById('returnForm');
const loadingModal = document.getElementById('loadingModal');

navigator.mediaDevices.getUserMedia({ video:true })
.then(stream => video.srcObject=stream)
.catch(err => alert("Camera access denied."));

captureBtn.onclick = () => {
    const maxWidth = 400;
    const maxHeight = 300;
    const tempCanvas = document.createElement('canvas');
    let w = video.videoWidth;
    let h = video.videoHeight;
    if (w > maxWidth) { h = h*(maxWidth/w); w = maxWidth; }
    if (h > maxHeight) { w = w*(maxHeight/h); h = maxHeight; }
    tempCanvas.width = w;
    tempCanvas.height = h;
    tempCanvas.getContext('2d').drawImage(video,0,0,w,h);
    const dataURL = tempCanvas.toDataURL('image/png',0.8);
    preview.src = dataURL;
    photoInput.value = dataURL;
};

returnForm.onsubmit = (e) => {
    loadingModal.style.display = "flex";
    setTimeout(()=>{ returnForm.submit(); }, 1200);
    e.preventDefault();
};