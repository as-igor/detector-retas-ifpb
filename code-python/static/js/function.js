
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
    .then(response => response.json())
    .then(data => {
        console.log('Atualização bem-sucedida:', data);
    })
    .catch(error => {
        console.error('Erro ao atualizar:', error);
    });
}
