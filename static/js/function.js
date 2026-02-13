document.addEventListener('DOMContentLoaded', function() {
    var valueInput = document.querySelectorAll('input[type="text"]');

    valueInput.forEach(function(input) {
        input.addEventListener('keyup', function(event) {
            if (event.key === 'Enter') {
                // Get the parameter name
                var paramName = this.getAttribute('id');
                
                // Trigger the applyChanges function from function.js
                applyChanges(paramName);
            }
        });
    });
});

function applyChanges(param) {
    const value = document.getElementById(param).value;

    const endpoint = '/change/' + param;

    // Simulação de um POST request usando a Fetch API
    fetch(endpoint, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            parameter: param,
            value: value,
        }),
    })
    .then(response => {
        if (!response.ok)
            throw new Error('Resposta não foi ok');
        return response.json();
    })
    .then(data => {
        showSuccessNotification(mensagens.pedido_update_sucesso, data.message);
    })
    .catch(error => {
        console.error('Erro ao atualizar:', error);
        showErrorNotification(mensagens.pedido_update_falha, 'Ocorreu algum erro. Tente novamente.');
    });
}
