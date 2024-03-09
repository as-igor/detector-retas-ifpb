from pymodbus.client import ModbusTcpClient
from pymodbus.payload import BinaryPayloadBuilder, Endian

def escrita_leitura_modbus(registrador, valor):
    client = ModbusTcpClient('localhost', 5020)   # Create client object
    client.connect()                           # connect to device, reconnect automatically
    valor = coloca_valor_layout_registrador(valor)# Convert to int values
    client.write_registers(registrador, valor, slave=1)   # set information in device
    result = client.read_holding_registers(registrador, 1, slave=1)  # get information from device
    print(f'leitura do registrador = {valor_inteiro(result.registers[0])}') # use information
    client.close()   

def coloca_valor_layout_registrador(valor):
    builder = BinaryPayloadBuilder(byteorder=Endian.Big, wordorder=Endian.Big)
    builder.reset() # Reset old entries
    builder.add_16bit_int(valor)
    return builder.to_registers()

def valor_inteiro(valor):
    if valor >= 32768:
        return valor - 65536
    return valor
