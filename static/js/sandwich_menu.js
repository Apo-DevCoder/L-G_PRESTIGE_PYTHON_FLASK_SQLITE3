function toggleMenu() {
  const sandMenu = document.getElementById('sandwich-menu');

  if (sandMenu.style.display === 'none' || sandMenu.style.display === '') {
    sandMenu.style.display = 'flex';
  } else {
    sandMenu.style.display = 'none';
  }
}