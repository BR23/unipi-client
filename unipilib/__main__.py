import time

from unipilib import status, on, off

print("Testing by turning everything on one by one with one second delay and next off again one by one with one second delay.")

for i in range(1,9):
    ret = on(circuit=i)
    print(status(circuit=i))
    time.sleep(1)
for i in range(1,9):
    ret = off(circuit=i)
    print(status(circuit=i))
    time.sleep(1)