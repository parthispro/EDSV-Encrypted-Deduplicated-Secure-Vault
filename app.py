from pathlib import Path

print("----------------Welcome To EDSV----------------\n")
print("-------------------plz follow the given procedure-------------------\n")

print("plz chose a option for Type : ")
while True : 




	choice = input("0 for Folder , 1 for Specific file : ")
	
	if choice == "0" :
	 location = Path(input("Enter location of Folder : "))

	 if location.is_dir() == True:
	  break

	 else : 
	  print ("plz enter a valid choice \n")

	elif choice == "1" :
	 location = Path(input("plz enter File path : "))

	 if location.exists() == True:
	  break

	 else : 
	  print ("plz enter a valid choice \n")

	else :
	 print ("plz enter a valid choice \n")
 
