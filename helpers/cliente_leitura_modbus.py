from pymodbus.client import ModbusTcpClient

def escrita_leitura_modbus(registrador, valor):
    client = ModbusTcpClient('localhost')   # Create client object
    client.connect()                           # connect to device, reconnect automatically
    client.write_register(registrador, valor, slave=1)   # set information in device
    result = client.read_holding_registers(registrador, 1, slave=1)  # get information from device
    print(f'leitura do registrador = {result.bits[0]}') # use information
    client.close()   