from mpi4py import MPI

comm=MPI.COMM_WORLD
rank = comm.rank
if comm.Get_size() < 6:
    raise SystemExit("this example needs at least 6 processes: "
                     "mpiexec -n 6 python deadLockProblems.py")
print("my rank is %i" % (rank))

if rank==1:
    data_send= "a"
    destination_process = 5
    source_process = 5

    data_received=comm.recv(source=source_process)
    comm.send(data_send,dest=destination_process)
    
    print ("sending data %s " %data_send + \
           "to process %d" %destination_process)
    print ("data received is = %s" %data_received)


     
if rank==5:
    data_send= "b"
    destination_process = 1
    source_process = 1

    comm.send(data_send,dest=destination_process)
    data_received=comm.recv(source=source_process)
    

    print ("sending data %s :" %data_send + \
           "to process %d" %destination_process)
    print ("data received is = %s" %data_received)

