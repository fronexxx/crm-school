import {Link} from "react-router-dom";
import './NotFound.css';

const NotFound = () => {
    return (
        <div className="not-found">
            <div className="not-found-content">
                <span className="not-found-label">PAGE NOT FOUND</span>
                <h1 className="not-found-code">404</h1>
                <h2 className="not-found-title">Oops! Lost in space?</h2>
                <p className="not-found-text">
                    The page you're looking for doesn't exist or has been moved.
                </p>
                <Link to="/" className="not-found-button">
                    Back to login
                </Link>
            </div>
        </div>
    );
};

export default NotFound;