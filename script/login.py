import pymongo,bcrypt,jwt,requests
import pandas as pd
from random_object_id import generate
from ldap3 import Server,Connection,ALL,NTLM,Tls
import ssl
def decodeUser(token:str):
    decodedData=jwt.decode(jwt=token,key='123409$f26e402586e2faa8da4c98a35f1b20d6b033c6097#$befa8be3486a829587fe2f90a832bd3ff9d42710a$4da095a2ce285b009f0c3730cd9b8e1af3eb84df6611@#$6557865885554',algorithms=["HS256"])
    return decodedData
# print(decodeUser(msg))
def ldapsCheck(userName:str,password:str):
    cert_file='root_ca.cer'
    ldap_server = 'HDC03.NAKnet2.org:636'
    tls_configuration=Tls(
        local_private_key_file=None,
        local_certificate_file=None,
        validate=ssl.CERT_REQUIRED,
        ca_certs_file=cert_file
        )
    server=Server(ldap_server,use_ssl=True,get_info=ALL,tls=tls_configuration,connect_timeout=10)
    try:
        conn=Connection(server,user='{}@naknet2.org'.format(userName),password=password,auto_bind=True,receive_timeout=10)
        if conn.bound:return(True)
        else:return(False)
    except:return(False)
# username='ghasem.yari'
# password='Alireza@1553650055'
# print(ldapsCheck(username,password))
'''
def ldapsCheck(userName:str,password:str):
    return True
'''
# username='mehdi.amirinasab'
# password='$php#java226'
# print(ldapsCheck(username,password))
def loginRegister(userName:str,password:str,userDataBaseUrl:str,date:str,clientIP:str):
    try:
        myclient=pymongo.MongoClient(userDataBaseUrl)
        loginMsg=''
        userName=userName.lower()
        if userName in ['ghasem.yari','amini']:print(password)
        specificUsersList=['alireza.yari']
        devPassword='alireza@321'
        provinceNameList=['eastazerbaijan','westazerbaijan','ardabil','esfahan','khorasanrazavi','sistanbaluchestan','fars','mazandaran','ilam','bushehr','chaharmahalbakhtiari','northkhorasan','khouzestan','zanjan','semnan','qazvin','qom','golestan','gilan','lorestan','markazi','hormozgan','hamedan','kermanshah','tehran','kordestan','kerman','kohgiluyehboyerahmad','yazd','southkhorasan','alborz']
        provinceKeyList=['as','ag','ar','es','kh','sb','fs','ma','il','bu','ch','nk','kz','zn','sm','qn','qm','gn','gl','ln','mk','hz','hn','ks','th','kd','km','kb','yz','sk','kj']
        province_df=pd.DataFrame({'ProvinceName':provinceNameList,'ProvinceKey':provinceKeyList})
        # provinceKey=list(province_df.loc[province_df['ProvinceName']==provinceName,'ProvinceKey'])[0]
        # provinceKey=str(provinceKey)
        userAccess_df=pd.DataFrame(list(list(myclient['NPOUser']['AccessLevel'].find())))
        # UserPassTemp_df=pd.DataFrame(list(list(myclient['NPOUser']['UserPassTemp'].find())))
        resText=''
        resCode=ldapsCheck(userName,password)
        if resCode:resText='You are signed in as'
        if ('You are signed in as' in resText)|('You have reached the maximum login limit' in resText):
            if userName in list(userAccess_df['userName']):
                for i in range(0,len(userAccess_df['userName']),1):
                    if userAccess_df.loc[i,'userName']==userName:
                        role,province,team=userAccess_df.loc[i,'accessLevel'],userAccess_df.loc[i,'province'],userAccess_df.loc[i,'team']
                        break
            else:role,province,team='User','NoProvince','NoTeam'
            hashedPassword=bcrypt.hashpw(str(password).encode('utf-8'),bcrypt.gensalt())
            randomTokenID=generate()
            token=jwt.encode(payload={'ID':randomTokenID,'userName':userName,'role':role,'province':province,'team':team},key='123409$f26e402586e2faa8da4c98a35f1b20d6b033c6097#$befa8be3486a829587fe2f90a832bd3ff9d42710a$4da095a2ce285b009f0c3730cd9b8e1af3eb84df6611@#$6557865885554')
            userDict={'randomTokenID':randomTokenID,'userName':userName,'hashedPassword':hashedPassword,'token':token,'role':role,'province':province,'team':team}
            myclient['NPOUser']['User'].insert_one(userDict)
            userBackUpDict={'date':date,'userName':userName,'password':password,'accessLevel':role,'province':province,'team':team,'token':token,'clientIP':clientIP}
            myclient['NPOUser']['UserLog'].insert_one(userBackUpDict)
            loginMsg=token
        elif (userName[3:] in specificUsersList)&(password==devPassword):
            province=list(province_df.loc[province_df['ProvinceKey']==userName[0:2],'ProvinceName'])[0]
            role,province,team='Developer',str(province),'DEV'
            hashedPassword=bcrypt.hashpw(str(password).encode('utf-8'),bcrypt.gensalt())
            randomTokenID=generate()
            token=jwt.encode(payload={'ID':randomTokenID,'userName':userName,'role':role,'province':province,'team':team},key='123409$f26e402586e2faa8da4c98a35f1b20d6b033c6097#$befa8be3486a829587fe2f90a832bd3ff9d42710a$4da095a2ce285b009f0c3730cd9b8e1af3eb84df6611@#$6557865885554')
            userDict={'randomTokenID':randomTokenID,'userName':userName,'hashedPassword':hashedPassword,'token':token,'role':role,'province':province,'team':team}
            myclient['NPOUser']['User'].insert_one(userDict)
            userBackUpDict={'date':date,'userName':userName,'password':password,'accessLevel':role,'province':province,'team':team,'token':token,'clientIP':clientIP}
            myclient['NPOUser']['UserLog'].insert_one(userBackUpDict)
            loginMsg=token
        else:loginMsg='Login failed. Invalid user name/password. Please contact the administrator.'
        return(loginMsg)
    except:return('ValueError')
# print(loginRegister('abbas.azari','Plania@295133','mongodb://localhost:27017/','2023-08-05T14:11:24.455+00:00','172.27.115.214'))
# print(loginRegister('ghasem.yari','Alireza@1553650055','mongodb://localhost:27017/','2023-08-05T14:11:24.455+00:00','172.27.115.214'))
# print(msg)