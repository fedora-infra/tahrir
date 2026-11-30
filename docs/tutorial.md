# Tutorial

1.  Ensure that the following software application packages are installed on your system.

    For Tiny Stage installation, you need the following.  
    ```
    ansible
    ansible-freeipa
    libvirt
    python3-jmespath
    vagrant
    vagrant-libvirt
    vagrant-hostmanager
    vagrant-sshfs
    ```

    For setting up Tahrir, you need the following.  
    ```
    gcc
    git
    libffi-devel
    libpq-devel
    npm
    poetry
    python3
    python3-devel
    supervisor
    tox
    ```

2.  Ensure that any Chromium-based or Firefox-based browser has been installed on your system.

    ```bash
    $ sudo dnf install google-chrome-stable
    ```

    ```bash
    $ sudo dnf install firefox
    ```

3.  Clone the tahrir repository to your local storage.

    ```bash
    $ git clone git@github.com:fedora-infra/tahrir.git
    ```

    ```
    Cloning into 'tahrir'...
    remote: Enumerating objects: 8967, done.
    remote: Counting objects: 100% (850/850), done.
    remote: Compressing objects: 100% (331/331), done.
    remote: Total 8967 (delta 678), reused 519 (delta 519), pack-reused 8117 (from 4)
    Receiving objects: 100% (8967/8967), 8.93 MiB | 4.34 MiB/s, done.
    Resolving deltas: 100% (5511/5511), done.
    ```

4.  Clone the tiny-stage repository to your local storage.

    ```bash
    $ git clone git@github.com:fedora-infra/tiny-stage.git
    ```

    ```
    Cloning into 'tiny-stage'...
    remote: Enumerating objects: 1712, done.
    remote: Counting objects: 100% (331/331), done.
    remote: Compressing objects: 100% (201/201), done.
    remote: Total 1712 (delta 139), reused 238 (delta 89), pack-reused 1381 (from 1)
    Receiving objects: 100% (1712/1712), 328.80 KiB | 470.00 KiB/s, done.
    Resolving deltas: 100% (737/737), done.
    ```

5.  Make the Tiny Stage local clone location your present working directory.

    ```bash
    $ cd tiny-stage
    ```

6.  Set up the `ipa` and `auth` virtual machines using Vagrant.
   
    This one-time step takes a while -- Approx. 30 to 45 minutes.

    ```bash
    $ vagrant up ipa auth
    ```

    ```
    Bringing machine 'ipa' up with 'libvirt' provider...
    Bringing machine 'auth' up with 'libvirt' provider...
    ```

7.  If problems strike later, one can easily reprovision the existing virtual machines.

    You need not set them up again from the ground up unless extremely necessary.

    ```bash
    $ vagrant provision ipa auth
    ```

    ```
    ==> ipa: Domain is not running. Please run `vagrant up` or `vagrant resume` first.
    ==> auth: Domain is not running. Please run `vagrant up` or `vagrant resume` first.
    ```

8.  Confirm that the virtual machines are indeed running.

    ```bash
    $ vagrant status
    ```

    ```
    Current machine states:
    
    ipa                       running (libvirt)
    auth                      running (libvirt)
    elections                 not created (libvirt)
    mirrormanager2            not created (libvirt)
    ipaclient                 not created (libvirt)
    tinystage                 not created (libvirt)
    fedocal                   not created (libvirt)
    src                       not created (libvirt)
    datagrepper               not created (libvirt)
    pagure                    not created (libvirt)
    
    This environment represents multiple VMs. The VMs are all listed
    above with their current state. For more information about a specific
    VM, run `vagrant status NAME`.
    ```

9.  Try visiting the FreeIPA frontend on your preferred web browser.

    On Firefox-based web browsers.  
    ![](pics/0001.png)

    On Chromium-based web browsers.  
    ![](pics/0002.png)

10. In Firefox-based web browsers, one can click on the "Advanced" button and then proceed to the FreeIPA frontend.

    ![](pics/0003.png)

11. In Chromium-based web browsers, one can visit the following page to add the following certificate using the "Import" button beside the "Trusted Certificates" header.

    ```
    chrome://certificate-manager/localcerts/usercerts
    ```

    ```bash
    $ cat synced_folders/ipa/ipa/ca.crt
    ```

    ![](pics/0004.png)

12. Revisiting the FreeIPA frontend should now just work on both kinds of web browsers.

    ![](pics/0005.png)

    ![](pics/0006.png)

    From here on out, we will be demonstrating in only Chromium-based web browsers.

13. Use the following credentials to log in to the FreeIPA frontend as the administrator.

    > **Username:** `admin`  
    > **Password:** `password`

    ![](pics/0007.png)

14. Now let us head back to the local clone location of the Tahrir project.

    ```bash
    $ cd tahrir
    ```

15. Execute the setup procedure using the Ansible Playbook.
    
    This one-time step takes a while -- Approx. 10 to 15 minutes.

    ```bash
    $ ansible-playbook ./devel/ansible/devel.yml
    ```

    ```
    [WARNING]: provided hosts list is empty, only localhost is available. 
    Note that the implicit localhost does not match 'all'
    
    PLAY [localhost] ********************************************************************************
    
    TASK [Gathering Facts] **************************************************************************
    ok: [localhost]
    
    TASK [local : Install RPM packages] *************************************************************
    ok: [localhost]
    
    TASK [local : Set Poetry to use Python 3.13] ****************************************************
    changed: [localhost]
    
    TASK [local : Install the backend] **************************************************************
    changed: [localhost]
    
    TASK [local : Create the devel directory] *******************************************************
    changed: [localhost]
    
    TASK [local : Get the tinystage CA cert] ********************************************************
    changed: [localhost]
    
    TASK [local : Load the content of the Tinystage CA cert] ****************************************
    ok: [localhost]
    
    TASK [local : Find where certifi's CA bundle is located] ****************************************
    ok: [localhost]
    
    TASK [local : Put tinystage root CA in the list of CA's for certifi] ****************************
    changed: [localhost]
    
    TASK [local : Register the frontend with the OIDC provider] *************************************
    changed: [localhost]
    
    TASK [local : Load the frontend's OIDC config] **************************************************
    ok: [localhost]
    
    TASK [local : Extract the frontend's OIDC client_id] ********************************************
    ok: [localhost]
    
    TASK [local : Register the API with the OIDC provider] ******************************************
    changed: [localhost]
    
    TASK [local : Create the frontend config file] **************************************************
    changed: [localhost]
    
    TASK [local : Create the backend config file] ***************************************************
    changed: [localhost]
    
    TASK [local : Create the Alembic config file] ***************************************************
    changed: [localhost]
    
    TASK [local : Create the fedora-messaging config file for the API] ******************************
    changed: [localhost]
    
    TASK [local : Get the badges assets] ************************************************************
    changed: [localhost]
    
    TASK [local : Create or update the database] ****************************************************
    changed: [localhost]
    
    TASK [local : Load the fedora badges in the DB] *************************************************
    changed: [localhost]
    
    TASK [local : Compute the badge rarities] *******************************************************
    changed: [localhost]
    
    TASK [local : Install the frontend] *************************************************************
    changed: [localhost]
    
    TASK [local : Create the supervisord config file] ***********************************************
    changed: [localhost]
    
    TASK [local : Start supervisord] ****************************************************************
    changed: [localhost]
    
    RUNNING HANDLER [local : reload supervisord] ****************************************************
    changed: [localhost]
    
    PLAY RECAP **************************************************************************************
    localhost : ok=25   changed=19   unreachable=0    failed=0    skipped=0    rescued=0    ignored=0
    ```

16. Check the service execution status using the following command.

    ```bash
    $ supervisorctl status
    ```

    ```
    api                              RUNNING   pid 726196, uptime 1:14:16
    frontend                         RUNNING   pid 726197, uptime 1:14:16
    ```

17. From the next time, one can quickly start the Tahrir project using the only following command.

    ```bash
    $ supervisorctl start api frontend
    ```

18. Head back to the FreeIPA frontend account session where you were logged in as the administrator.

    ![](pics/0008.png)

19. Pick two existing users from the list for application sysadmin and general user roles.

    Here we would pick the users `adamnelson` and `ashleycook` for the said roles respectively.

    For e.g. Adam Nelson (`adamnelson` for **Application Sysadmin**)  
    ![](pics/0009.png)
    
    For e.g. Ashley Cook (`ashleycook` for **General User**)  
    ![](pics/0010.png)

20. Note the specific groups for the designated roles.

    Here it would be `infra` for application sysadmins as well as `signed_fpca` for general users.

    For e.g. anyone in the `infra` group can be an **Application Sysadmins**  
    ![](pics/0011.png)
    
    For e.g. anyone in the `signed_fpca` group can be a **General Users**  
    ![](pics/0012.png)

21. To ensure that the frontend understands these group role mappings, the configuration needs to be updated.

    ```bash
    $ nano frontend/src/features/util.js
    ```

    In this particular example, here is what the changes would look like.

    ```
    ....
    export const owners = "signed_fpca";
    export const admins = "infra";
    ....
    ```

22. To ensure that the backend understands these group role mappings, the configuration needs to be updated.

    ```bash
    $ nano devel/run/tahrir.cfg
    ```

    In this particular example, here is what the changes would look like.

    ```
    TAHRIR_OWNER_GROUPS = ["signed_fpca"]
    TAHRIR_ADMIN_GROUPS = ["infra"]
    ```

23. Restart the service execution for both frontend and backend so that these new changes take effect.

    ```bash
    $ supervisorctl restart api frontend
    ```

    ```
    api: stopped
    frontend: stopped
    api: started
    frontend: started
    ```

24. Keep inspecting the execution logs on a separate terminal session while the service runs.

    ```bash
    $ tail -f devel/run/*.log
    ```

    ```
    tail -f devel/run/*.log
    ==> devel/run/api.log <==
    127.0.0.1 - - [30/Nov/2026 14:32:11] "GET /pngs/askbot-curious-penguin-04.png HTTP/1.1" 200 -
    127.0.0.1 - - [30/Nov/2026 14:32:11] "GET /pngs/koji-if-you-build-it-03.png HTTP/1.1" 200 -
    127.0.0.1 - - [30/Nov/2026 14:32:11] "GET /pngs/irc-secretary-general.png HTTP/1.1" 200 -
    127.0.0.1 - - [30/Nov/2026 14:32:11] "GET /pngs/badger-03.png HTTP/1.1" 200 -
    127.0.0.1 - - [30/Nov/2026 14:32:11] "GET /pngs/cookie-stroopwafel.png HTTP/1.1" 200 -
    127.0.0.1 - - [30/Nov/2026 14:32:11] "GET /pngs/is-this-thing-on-04.png HTTP/1.1" 200 -
    127.0.0.1 - - [30/Nov/2026 14:32:11] "GET /pngs/2_badge_340.png HTTP/1.1" 200 -
    127.0.0.1 - - [30/Nov/2026 14:32:11] "GET /pngs/kernel_tester_10.png HTTP/1.1" 200 -
    127.0.0.1 - - [30/Nov/2026 14:32:11] "GET /pngs/badger-01.5.png HTTP/1.1" 200 -
    127.0.0.1 - - [30/Nov/2026 14:32:11] "GET /pngs/videographer.png HTTP/1.1" 200 -
    
    ==> devel/run/frontend.log <==
    > vite --host 0.0.0.0 --clearScreen false
    
      VITE v8.3.8  ready in 165 ms
    
      ➜  Local:   http://localhost:5173/
      ➜  Network: http://192.168.0.128:5173/  wlp1s0
      ➜  Network: http://10.0.0.2:5173/       eth0
      ➜  Network: http://192.168.122.1:5173/  virbr0
    
    ==> devel/run/supervisord.log <==
    2026-11-30 13:13:51,244 INFO success: api entered RUNNING state, process has stayed up for > than 1 seconds (startsecs)
    2026-11-30 13:13:51,244 INFO success: frontend entered RUNNING state, process has stayed up for > than 1 seconds (startsecs)
    2026-11-30 14:30:30,326 INFO waiting for api to stop
    2026-11-30 14:30:30,554 INFO stopped: api (exit status 0)
    2026-11-30 14:30:30,555 INFO waiting for frontend to stop
    2026-11-30 14:30:30,575 WARN stopped: frontend (exit status 143)
    2026-11-30 14:30:30,577 INFO spawned: 'api' with pid 740205
    2026-11-30 14:30:32,145 INFO success: api entered RUNNING state, process has stayed up for > than 1 seconds (startsecs)
    2026-11-30 14:30:32,148 INFO spawned: 'frontend' with pid 740219
    2026-11-30 14:30:33,536 INFO success: frontend entered RUNNING state, process has stayed up for > than 1 seconds (startsecs)
    ```

25. Open up the application frontend on your preferred web browser.

    ```
    http://localhost:5173/
    ```

    ![](pics/0013.png)

26. Let us log into the application frontend using the user account of the application sysadmin role.

    In this particular example, we will use the following credentials.

    > **Username**: `adamnelson`  
    > **Password**: `password`

    ![](pics/0014.png)

27. Since this user account is logging in here for the first time, authorize the access for `localhost` service.

    ![](pics/0015.png)

28. The login should succeed and the user home page should be presented next.

    ![](pics/0016.png)

29. Access the administrator controls from the top right drop down menu on the navbar.

    As the user account belongs to the application sysadmin role, they have *unrestricted access* to the application service.

    ![](pics/0017.png)

30. Now sign out from the top right drop down menu on the navbar and clear the session cookies.

    ![](pics/0018.png)

31. Let us log into the application frontend using the user account for the general user role.

    In this particular example, we will use the following credentials.

    > **Username**: `ashleycook`  
    > **Password**: `password`

    ![](pics/0019.png)

32. Since this user account is logging in here for the first time, authorize the access for `localhost` service.

    ![](pics/0020.png)

33. The login should succeed and the user home page should be presented next.

    ![](pics/0021.png)

34. Access the administrator controls from the top right drop down menu on the navbar.

    As the user account belongs to the general user role, they have *limited access* to the application service.

    ![](pics/0022.png)

35. Now sign out from the top right drop down menu on the navbar and clear the session cookies.

    ![](pics/0023.png)

36. Continue exploring the application service using various accounts for the full functionality.

    ![](pics/0024.png)

37. The following repository branches are intended for the following purposes.

    `develop` branch is where the active development of the application project takes place first.

    `staging` branch is for the deployments against the staging environment (i.e. https://badges.stg.fedoraproject.org/).

    `stable` branch is for the deployments against the production environment (i.e. https://badges.fedoraproject.org/).

    Changes go from the `develop` branch, to the `staging` branch and finally to the `stable` branch.

38. The artwork assets for Fedora Badges are stored here.

    ```
    https://forge.fedoraproject.org/apps/badges-assets
    ```

    The artwork assets get automatically synced after 5 to 10 minutes of their merge into the `main` branch.

    All the operational requests happen there as well.
