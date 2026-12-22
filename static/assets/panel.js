const content = document.querySelector('#content');
const notice = document.querySelector('#notice');
let me, view = 'dashboard';
const labels = {dashboard:'Visão geral',products:'Produtos',stock:'Estoque',sales:'Vendas',finance:'Financeiro',customers:'Clientes',suppliers:'Fornecedores'};
const escapeHtml = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const money = n => Number(n || 0).toLocaleString('pt-BR',{style:'currency',currency:'BRL'});
async function api(path, options = {}) {
  const response = await fetch('/api' + path, { ...options, headers:{'Content-Type':'application/json','X-Atrio-Request':'1',...(options.headers || {})} });
  if(response.status === 401){ location.href='/entrar'; throw new Error('Sessão encerrada.'); }
  const result = await response.json();
  if(!response.ok) throw new Error(typeof result.detail === 'string' ? result.detail : 'Confira os dados informados.');
  return result;
}
function showError(error){ notice.textContent=error.message || 'Não foi possível concluir a operação.'; notice.hidden=false; }
const cell = value => `<td>${escapeHtml(value)}</td>`;
function table(heads, rows){return rows.length ? `<table class="table"><thead><tr>${heads.map(h=>`<th>${escapeHtml(h)}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr>${r.map(cell).join('')}</tr>`).join('')}</tbody></table>`:'<div class="empty"><b>◌</b>Nenhum registro por enquanto.</div>';}
function options(items,value,label){return items.map(x=>`<option value="${escapeHtml(x[value])}">${escapeHtml(x[label])}</option>`).join('');}
function field(label,name,type='text',extra=''){return `<label>${label}<input name="${name}" type="${type}" ${extra}></label>`;}
function select(label,name,items){return `<label>${label}<select name="${name}" required>${items}</select></label>`;}
function form(title,fields){return `<div class="panel"><h3>${title}</h3><form id="entry"><div class="form-grid">${fields}</div><div class="form-actions"><button class="button small">Salvar</button></div></form></div>`;}
async function render(){
  notice.hidden=true; document.querySelector('#page-title').textContent=labels[view]; document.querySelector('#breadcrumb').textContent=labels[view].toUpperCase();
  document.querySelectorAll('#menu button').forEach(b=>b.classList.toggle('active',b.dataset.view===view));
  content.innerHTML='<div class="empty">Carregando...</div>';
  try {
    if(view==='dashboard'){
      const d=await api('/dashboard');
      content.innerHTML=`<div class="welcome"><h2>Olá, ${escapeHtml(me.user.name.split(' ')[0])} 👋</h2><p>Acompanhe os principais números da sua empresa.</p></div><div class="stats"><div class="stat"><span class="icon">↗</span><small>VENDAS NO MÊS</small><strong>${money(d.month_revenue)}</strong><p class="muted">${d.month_sales_count} venda(s) no mês</p></div><div class="stat"><span class="icon">◫</span><small>SALDO EM CAIXA</small><strong>${money(d.cash)}</strong><p class="muted">Lançamentos pagos</p></div><div class="stat"><span class="icon">▤</span><small>PRODUTOS ATIVOS</small><strong>${d.product_count}</strong><p class="muted">${d.stock_units} unidades em estoque</p></div><div class="stat"><span class="icon">♙</span><small>CLIENTES</small><strong>${d.customer_count}</strong><p class="muted">Clientes cadastrados</p></div></div><div class="grid"><div class="panel"><h3>Atividades recentes</h3><p class="sub">Últimas ações realizadas no sistema</p>${table(['Atividade','Detalhes'],d.activities.map(a=>[a.action,a.detail]))}</div><div class="panel"><h3>Atenção ao estoque</h3><p class="sub">Produtos com saldo baixo</p>${table(['Produto','Saldo','Mínimo'],d.low_stock.map(p=>[p.name,p.quantity,p.minimum]))}</div></div>`;
      return;
    }
    let html='', endpoint='', build=x=>x;
    const branches=options(me.branches,'id','name');
    if(view==='products'){
      const data=await api('/products'); endpoint='/products';
      html=form('Cadastrar produto',field('Nome','name','text','required minlength="2"')+field('SKU','sku','text','required')+field('Preço de venda (R$)','price','number','min="0" step="0.01" value="0" required')+field('Custo (R$)','cost','number','min="0" step="0.01" value="0" required')+field('Estoque mínimo','minimum','number','min="0" value="0" required')+field('Estoque inicial','initial_quantity','number','min="0" value="0" required')+select('Unidade','branch_id',branches));
      html+=`<div class="panel"><div class="toolbar"><h2>Produtos cadastrados</h2><span class="muted">${data.length} produto(s)</span></div>${table(['Produto','SKU','Preço','Saldo'],data.map(p=>[p.name,p.sku,money(p.price),p.quantity]))}</div>`;
    } else if(view==='stock'){
      const products=await api('/products'); endpoint='/stock';
      html=form('Movimentar estoque',select('Produto','product_id',options(products,'id','name'))+select('Unidade','branch_id',branches)+field('Quantidade (negativo para saída)','delta','number','required')+field('Observação','note'));
      html+=`<div class="panel"><h3>Saldo por produto</h3>${table(['Produto','SKU','Quantidade','Mínimo'],products.map(p=>[p.name,p.sku,p.quantity,p.minimum]))}</div>`;
    } else if(view==='sales'){
      const [products,data]=await Promise.all([api('/products'),api('/sales')]); endpoint='/sales';
      html=form('Registrar venda',select('Produto','product_id',options(products,'id','name'))+field('Quantidade','quantity','number','min="1" value="1" required')+select('Unidade','branch_id',branches)+select('Pagamento','payment',['Pix','Dinheiro','Cartão','Boleto','Outro'].map(x=>`<option>${x}</option>`).join('')));
      build=x=>({branch_id:x.branch_id,payment:x.payment,items:[{product_id:x.product_id,quantity:x.quantity}]});
      html+=`<div class="panel"><h3>Vendas recentes</h3>${table(['Pedido','Pagamento','Total','Situação'],data.map(s=>['#'+s.id,s.payment,money(s.total),s.status]))}</div>`;
    } else if(view==='finance'){
      const data=await api('/finance'); endpoint='/finance';
      html=form('Novo lançamento',field('Descrição','description','text','required minlength="2"')+field('Valor (R$)','amount','number','min="0.01" step="0.01" required')+select('Tipo','direction','<option value="entrada">Entrada</option><option value="saida">Saída</option>')+select('Situação','status','<option>Pago</option><option>Pendente</option>')+select('Unidade','branch_id',branches));
      html+=`<div class="panel"><h3>Movimentações financeiras</h3>${table(['Descrição','Tipo','Valor','Situação'],data.map(x=>[x.description,x.direction,money(x.amount),x.status]))}</div>`;
    } else {
      const data=await api('/contacts/'+view); endpoint='/contacts/'+view;
      html=form(view==='customers'?'Cadastrar cliente':'Cadastrar fornecedor',field('Nome','name','text','required minlength="2"')+field('CPF ou CNPJ','tax_id')+field('E-mail','email','email')+field('Telefone','phone'));
      html+=`<div class="panel"><h3>Cadastros</h3>${table(['Nome','Documento','E-mail','Telefone'],data.map(x=>[x.name,x.tax_id,x.email,x.phone]))}</div>`;
    }
    content.innerHTML=html;
    const entry=document.querySelector('#entry');
    entry.addEventListener('submit',async e=>{e.preventDefault(); const button=entry.querySelector('button'); button.disabled=true; notice.hidden=true; try {await api(endpoint,{method:'POST',body:JSON.stringify(build(Object.fromEntries(new FormData(entry))))}); await render();} catch(err){showError(err);} finally {button.disabled=false;}});
  }catch(err){content.innerHTML='<div class="empty">Não foi possível carregar os dados.</div>'; showError(err);}
}
document.querySelector('#menu').addEventListener('click', e=>{const button=e.target.closest('button[data-view]'); if(button){view=button.dataset.view;render();}});
document.querySelector('#logout').addEventListener('click',async()=>{try{await api('/auth/logout',{method:'POST'});location.href='/entrar';}catch(e){showError(e);}});
(async()=>{try{me=await api('/me');document.querySelector('#company').textContent=me.company.name;await render();}catch(e){showError(e);}})();
