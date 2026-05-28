import psutil

def suspend_process(pid):

    try:
        process = psutil.Process(pid)
        process.suspend()
        print("Process suspended:", pid)

    except:
        pass


def kill_process(pid):

    try:
        process = psutil.Process(pid)
        process.kill()
        print("Process terminated:", pid)

    except:
        pass
