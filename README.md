This code contains a comprehensive list of functions that will calculate a robot's position, direction, and needed velocity and then send the commands to the Robot. Path instructions can be given in two text files and model code is given as a template.

First find the Rasberry Pi's IP.

Connect the robot to your computer making sure your Rasberry Pi is connected to network.
Open Terminal and run ifconfig. Note the IP in the general form (xx.xx.xx.xx) in the first line of the last block of output text.
Disconnect the robot from the setup.

Download FileZilla and connect via the application prompts.
Ex. Host: xx.xx.xx.xx, Username: pi, Password, Port
Transfer files accordingly via the FileZilla application.
Use ssh pi@xx.xx.xx.xx on your local terminal.

Your robot is now connected. Upload the files from your IDE to the robot, Run the file in the terminal connected to the robot.
