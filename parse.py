def getPts(ptsTxtFile):
    points = []
    seqs = []
    try:
        with open(ptsTxtFile, "r") as ptsFile:
            while True:
                line = ptsFile.readline().strip('\n')
                if not line:
                    break
                action = line.split(" ")
                points.append((float(action[0]), float(action[1])))
                if len(action) > 2:
                    seqs.append(action[2])
        return points, seqs
    except FileNotFoundError:
        print(f"Error: File '{ptsTxtFile}' not found.")
        return [], []
    except Exception as e:
        print(f"Error reading file '{ptsTxtFile}': {str(e)}")
        return [], []
