// Máscara DD/MM/AAAA enquanto digita
document.getElementById('data').addEventListener('input', function (e) {
    let v = e.target.value.replace(/\D/g, '');
    if (v.length > 8) v = v.slice(0, 8);

    if (v.length >= 5) {
        e.target.value = v.slice(0, 2) + '/' + v.slice(2, 4) + '/' + v.slice(4);
    } else if (v.length >= 3) {
        e.target.value = v.slice(0, 2) + '/' + v.slice(2);
    } else {
        e.target.value = v;
    }
});

// Envio do formulário para o backend Python
document.getElementById('formSigno').addEventListener('submit', async function (e) {
    e.preventDefault();

    const nome = document.getElementById('nome').value.trim();
    const data = document.getElementById('data').value.trim();
    const btn = document.getElementById('btnEnviar');

    if (!/^\d{2}\/\d{2}\/\d{4}$/.test(data)) {
        alert('Formato inválido. Use DD/MM/AAAA (exemplo: 15/07/1990)');
        return;
    }

    btn.disabled = true;
    btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Consultando...';

    try {
        const resp = await fetch('/api/descobrir', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ nome: nome, data: data })
        });

        const resultado = await resp.json();

        if (!resp.ok) {
            alert(resultado.erro || 'Erro ao consultar o signo.');
            return;
        }

        mostrarResultado(resultado.signo, resultado.data_formatada);
    } catch (err) {
        console.error(err);
        alert('Não foi possível conectar ao servidor. Verifique se o Python está rodando.');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<i class="bi bi-search me-2"></i>Descobrir meu Signo';
    }
});

function mostrarResultado(signo, dataFormatada) {
    document.getElementById('simbolo').textContent = signo.simbolo;
    document.getElementById('nomeSigno').textContent = signo.nome;
    document.getElementById('dataFormatada').textContent = dataFormatada;
    document.getElementById('periodo').textContent = signo.datas;
    document.getElementById('elemento').textContent = signo.elemento;
    document.getElementById('planeta').textContent = signo.planeta;
    document.getElementById('modalidade').textContent = signo.modalidade;
    document.getElementById('caracteristicas').textContent = signo.caracteristicas;
    document.getElementById('compatibilidade').textContent = signo.compatibilidade;

    const cor = signo.cor;
    document.getElementById('headerSigno').style.background =
        `linear-gradient(135deg, ${cor}cc, ${cor}66)`;

    document.querySelectorAll('.icon-cor').forEach(el => {
        el.style.color = cor;
    });

    const listaFortes = document.getElementById('pontosFortes');
    listaFortes.innerHTML = '';
    signo.pontos_fortes.forEach(p => {
        listaFortes.innerHTML +=
            `<li class="list-group-item border-0 ps-0"><i class="bi bi-plus-circle text-success me-2"></i>${p}</li>`;
    });

    const listaFracos = document.getElementById('pontosFracos');
    listaFracos.innerHTML = '';
    signo.pontos_fracos.forEach(p => {
        listaFracos.innerHTML +=
            `<li class="list-group-item border-0 ps-0"><i class="bi bi-dash-circle text-danger me-2"></i>${p}</li>`;
    });

    document.getElementById('formulario').classList.add('hidden');
    document.getElementById('resultado').classList.remove('hidden');
}

function voltar() {
    document.getElementById('resultado').classList.add('hidden');
    document.getElementById('formulario').classList.remove('hidden');
    document.getElementById('data').value = '';
    document.getElementById('nome').value = '';
}
