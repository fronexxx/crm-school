import {useParams} from "react-router-dom";
import SetPasswordComponent from "../SetPasswordComponent/SetPasswordComponent";
import {managerService} from "../../services/managerService";
import {useState} from "react";

const RecoveryPasswordComponent = () => {
    const {recoveryToken} = useParams();

    return (
        <SetPasswordComponent
            title="Recover Password"
            onSubmitPassword={(data) => managerService.recoveryPassword(recoveryToken, data)}
            tokenData={{token: recoveryToken, token_type: 'recovery'}}

        />
    );
};

export default RecoveryPasswordComponent;