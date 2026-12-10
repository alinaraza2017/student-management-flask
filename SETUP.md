# Execution guide

## EC2 Ubuntu setup
```bash
sudo apt update
sudo apt install -y fontconfig openjdk-21-jre git curl ca-certificates
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo $VERSION_CODENAME) stable" | sudo tee /etc/apt/sources.list.d/docker.list
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo wget -O /etc/apt/keyrings/jenkins-keyring.asc https://pkg.jenkins.io/debian-stable/jenkins.io-2026.key
echo 'deb [signed-by=/etc/apt/keyrings/jenkins-keyring.asc] https://pkg.jenkins.io/debian-stable binary/' | sudo tee /etc/apt/sources.list.d/jenkins.list
sudo apt update
sudo apt install -y jenkins
sudo usermod -aG docker jenkins
sudo systemctl enable --now docker jenkins
sudo systemctl restart jenkins
sudo cat /var/lib/jenkins/secrets/initialAdminPassword
java -version
docker --version
docker compose version
sudo systemctl status jenkins --no-pager
```
If Jenkins repository key or Java requirements change, use https://www.jenkins.io/doc/book/installing/linux/ . Docker group membership is root-equivalent; use a dedicated lab instance.

Open http://PUBLIC_IP:8080, unlock Jenkins, install suggested plugins, then install GitHub, Docker Pipeline, JUnit, Email Extension and Pipeline if missing.

## GitHub (local VS Code terminal, inside project folder)
Edit EMAIL_TO in Jenkinsfile first.
```bash
git init
git add .
git commit -m "Initial CI/CD application"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/student-management-flask.git
git push -u origin main
```
Create an empty GitHub repository first. For private repositories add Git credentials to Jenkins SCM.

## Jenkins credentials
Manage Jenkins > Credentials > System > Global > Add Credentials > Secret text.
Create ID `student-management-flask-db` with a strong alphanumeric password (use a strong password). Also create `student-management-flask-root` with a different strong password. Keep passwords stable across builds because database volumes persist. Never commit secrets.

## Email
Manage Jenkins > System: set Jenkins URL to reachable public URL. Under Extended E-mail Notification set SMTP server smtp.gmail.com, port 465, SSL enabled (TLS checkbox off), SMTP authentication using a Gmail address and app password stored in Jenkins credentials. Set matching system admin/sender email. Configure standard E-mail Notification too if using its test button. Gmail requires 2-step verification and app-password eligibility. Save and test via pipeline.

## Run
Create Pipeline job (see report section 3). Run Build Now. Add webhook after first run. Push a change and check automatic trigger. For diagnostics on EC2:
```bash
sudo docker ps
sudo docker network ls
sudo docker logs student-management-flask-app-1
sudo docker logs student-management-flask-db-1
curl -f http://localhost:5000/
```
Do not delete database volumes unless intentionally resetting data. Restrict public access and stop EC2 when finished to avoid charges.