while true
do
    export CURL_CA_BUNDLE=/var/run/secrets/kubernetes.io/serviceaccount/ca.crt
    echo "Testing artifactory"
    curl -v https://artifactory.corp.int
    echo "------------------------------------------------------------"
    echo "Testing cyberark"
    curl -v --request GET --url "https://cyberark-ccp.corp.int/AIMWebService/api/Accounts?AppID=AIM_APPID_X&safe=APP_SAMPLEAPP_X;object=APP_SAMPLEAPP_X" --header 'Content-Type: application/json'
    sleep 60
done & #THIS IS A BACKGROUND LOOP which outputs to stdout
while true
do
    echo "Running in foreground..."
    openssl x509 -in /var/run/secrets/kubernetes.io/serviceaccount/ca.crt -text -noout
    sleep 10
done