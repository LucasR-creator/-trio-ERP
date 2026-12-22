const form = document.querySelector('form');
form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const message = form.querySelector('.message');
  const button = form.querySelector('button');
  message.textContent = ''; button.disabled = true;
  try {
    const response = await fetch('/api/auth/' + (form.id === 'login' ? 'login' : 'register'), {method:'POST',headers:{'Content-Type':'application/json','X-Atrio-Request':'1'},body:JSON.stringify(Object.fromEntries(new FormData(form)))});
    const result = await response.json();
    if (!response.ok) throw new Error(typeof result.detail === 'string' ? result.detail : 'Confira os dados informados.');
    window.location.href = '/painel';
  } catch (error) { message.textContent = error.message || 'Não foi possível conectar ao servidor.'; }
  finally { button.disabled = false; }
});
