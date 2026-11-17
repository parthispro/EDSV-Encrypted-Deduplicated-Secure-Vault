from pathlib import Path
import os

print("----------------Welcome To EDSV----------------\n")
print("-------------------plz follow the given procedure-------------------\n")

print("plz chose a option for Type : ")
while True:
    choice = input("0 for Folder , 1 for Specific file : ")
    
    if choice == "0":
        location = Path(input("Enter location of Folder : "))
        if location.is_dir():
            break
        else:
            print("plz enter a valid choice \n")

    elif choice == "1":
        location = Path(input("plz enter File path : "))
        
        if location.is_file():
            break
        else:
            print("plz enter a valid choice \n")

    else:
        print("plz enter a valid choice \n")

if choice == "0":
    for folder, subfolders, files in os.walk(location):
        subfolders[:] = [x for x in subfolders if not x.startswith(".")]
        for name in files:
            if name.startswith("."):
                print("skiping ", name)
                continue
            print(name)

elif choice == "1":
   for files in os.walk(location):
     files[:] = [x in folder if not x.startswith(".")]
     for name in files:
          if name.startswith("."):
              print("skipping", name)
              continue
         print(name)
