const licencePanel = document.getElementById('software-licences');
document.querySelector('a[href="#software-licences"]').addEventListener('click', () => {
  licencePanel.open = true;
});
if (location.hash === '#software-licences') licencePanel.open = true;
